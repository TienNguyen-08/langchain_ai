"""URL Fetcher Tool - Download and parse content from URLs."""

import logging
import re
from typing import Any, Dict, Optional
from pathlib import Path
from urllib.parse import urlparse, urljoin
import asyncio

try:
    import httpx
    from markdownify import markdownify as md
except ImportError:
    httpx = None
    md = None

logger = logging.getLogger(__name__)


class URLFetcherTool:
    """Tool for fetching and parsing content from URLs.
    
    Responsibilities:
    - Download content from URLs
    - Parse HTML to text/markdown
    - Extract metadata
    - Save content to file if needed
    """
    
    def __init__(
        self,
        timeout: int = 30,
        max_content_length: int = 10 * 1024 * 1024,  # 10MB
        user_agent: str = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
    ):
        """Initialize URL Fetcher Tool.
        
        Args:
            timeout: Request timeout in seconds
            max_content_length: Maximum content length to download (bytes)
            user_agent: User agent string for requests
        """
        if httpx is None:
            raise ImportError(
                "httpx and markdownify are required for URL fetching. "
                "Install with: pip install httpx markdownify"
            )
        
        self.timeout = timeout
        self.max_content_length = max_content_length
        self.user_agent = user_agent
        self.client = None
    
    def _is_valid_url(self, url: str) -> bool:
        """Check if URL is valid.
        
        Args:
            url: URL string to validate
            
        Returns:
            True if URL is valid
        """
        try:
            result = urlparse(url)
            return all([result.scheme, result.netloc])
        except Exception:
            return False
    
    def _extract_url_from_text(self, text: str) -> Optional[str]:
        """Extract URL from text message.
        
        Args:
            text: Text that may contain URL
            
        Returns:
            Extracted URL or None
        """
        # Common URL patterns
        url_patterns = [
            r'https?://[^\s<>"{}|\\^`\[\]]+',  # Standard HTTP/HTTPS URLs
            r'www\.[^\s<>"{}|\\^`\[\]]+',     # www. URLs
        ]
        
        for pattern in url_patterns:
            matches = re.findall(pattern, text)
            if matches:
                url = matches[0]
                # Add https:// if missing
                if url.startswith('www.'):
                    url = 'https://' + url
                if self._is_valid_url(url):
                    return url
        
        return None
    
    async def _create_client(self):
        """Create HTTP client if not exists."""
        if self.client is None:
            self.client = httpx.AsyncClient(
                timeout=self.timeout,
                follow_redirects=True,
                headers={"User-Agent": self.user_agent}
            )
    
    async def _close_client(self):
        """Close HTTP client."""
        if self.client:
            await self.client.aclose()
            self.client = None
    
    async def fetch_url(
        self,
        url: str,
        save_to_file: bool = False,
        output_dir: str = "./document"
    ) -> Dict[str, Any]:
        """Fetch content from URL.
        
        Args:
            url: URL to fetch
            save_to_file: Whether to save content to file
            output_dir: Directory to save file if save_to_file is True
            
        Returns:
            Dictionary with fetched content and metadata
        """
        if not self._is_valid_url(url):
            return {
                "success": False,
                "error": f"Invalid URL: {url}",
                "url": url
            }
        
        await self._create_client()
        
        try:
            # Fetch URL
            logger.info(f"Fetching URL: {url}")
            response = await self.client.get(url)
            response.raise_for_status()
            
            # Check content length
            content_length = len(response.content)
            if content_length > self.max_content_length:
                return {
                    "success": False,
                    "error": f"Content too large: {content_length} bytes (max: {self.max_content_length})",
                    "url": url,
                    "content_length": content_length
                }
            
            # Detect content type
            content_type = response.headers.get("content-type", "").lower()
            
            # Parse content based on type
            if "text/html" in content_type or url.endswith((".html", ".htm")):
                # HTML content - convert to markdown
                html_content = response.text
                text_content = self._parse_html(html_content, url)
                file_extension = ".html"
            elif "application/pdf" in content_type or url.endswith(".pdf"):
                # PDF - save as binary
                text_content = f"[PDF Document from {url}]"
                file_extension = ".pdf"
                binary_content = response.content
            elif "text/plain" in content_type or url.endswith(".txt"):
                # Plain text
                text_content = response.text
                file_extension = ".txt"
            elif "application/json" in content_type or url.endswith(".json"):
                # JSON
                try:
                    json_data = response.json()
                    text_content = str(json_data)
                    file_extension = ".json"
                except Exception:
                    text_content = response.text
                    file_extension = ".txt"
            else:
                # Try to parse as text
                try:
                    text_content = response.text
                    file_extension = ".txt"
                except Exception:
                    return {
                        "success": False,
                        "error": f"Unsupported content type: {content_type}",
                        "url": url,
                        "content_type": content_type
                    }
            
            # Extract metadata
            metadata = {
                "url": url,
                "content_type": content_type,
                "content_length": content_length,
                "status_code": response.status_code,
                "headers": dict(response.headers),
            }
            
            # Save to file if requested
            saved_file_path = None
            if save_to_file:
                saved_file_path = await self._save_content(
                    url=url,
                    content=text_content,
                    binary_content=binary_content if "binary_content" in locals() else None,
                    file_extension=file_extension,
                    output_dir=output_dir
                )
                metadata["saved_file_path"] = saved_file_path
            
            result = {
                "success": True,
                "url": url,
                "text": text_content,
                "metadata": metadata,
                "file_extension": file_extension,
            }
            
            if saved_file_path:
                result["saved_file_path"] = saved_file_path
            
            logger.info(f"Successfully fetched URL: {url} ({len(text_content)} characters)")
            return result
            
        except httpx.HTTPStatusError as e:
            logger.error(f"HTTP error fetching {url}: {e}")
            return {
                "success": False,
                "error": f"HTTP {e.response.status_code}: {str(e)}",
                "url": url,
                "status_code": e.response.status_code
            }
        except httpx.TimeoutException:
            logger.error(f"Timeout fetching {url}")
            return {
                "success": False,
                "error": f"Request timeout after {self.timeout} seconds",
                "url": url
            }
        except Exception as e:
            logger.error(f"Error fetching {url}: {str(e)}", exc_info=True)
            return {
                "success": False,
                "error": f"Error fetching URL: {str(e)}",
                "url": url
            }
    
    def _parse_html(self, html_content: str, base_url: str = "") -> str:
        """Parse HTML content to markdown/text.
        
        Args:
            html_content: HTML content
            base_url: Base URL for resolving relative links
            
        Returns:
            Parsed text/markdown content
        """
        if md is None:
            # Fallback: simple text extraction
            from html.parser import HTMLParser
            
            class TextExtractor(HTMLParser):
                def __init__(self):
                    super().__init__()
                    self.text = []
                    self.skip_tags = {"script", "style", "meta", "link"}
                
                def handle_data(self, data):
                    if data.strip():
                        self.text.append(data.strip())
                
                def handle_starttag(self, tag, attrs):
                    if tag in self.skip_tags:
                        self.skip_tags.add(tag)
                
                def handle_endtag(self, tag):
                    if tag in self.skip_tags:
                        self.skip_tags.discard(tag)
            
            parser = TextExtractor()
            parser.feed(html_content)
            return "\n\n".join(parser.text)
        
        # Use markdownify to convert HTML to markdown
        try:
            markdown = md(
                html_content,
                heading_style="ATX",
                bullets="•",
                strip=['script', 'style', 'meta', 'link']
            )
            return markdown
        except Exception as e:
            logger.warning(f"Error converting HTML to markdown: {e}, using fallback")
            # Fallback to simple extraction
            from html.parser import HTMLParser
            
            class TextExtractor(HTMLParser):
                def __init__(self):
                    super().__init__()
                    self.text = []
                    self.skip_tags = {"script", "style", "meta", "link"}
                
                def handle_data(self, data):
                    if data.strip():
                        self.text.append(data.strip())
                
                def handle_starttag(self, tag, attrs):
                    if tag in self.skip_tags:
                        self.skip_tags.add(tag)
                
                def handle_endtag(self, tag):
                    if tag in self.skip_tags:
                        self.skip_tags.discard(tag)
            
            parser = TextExtractor()
            parser.feed(html_content)
            return "\n\n".join(parser.text)
    
    async def _save_content(
        self,
        url: str,
        content: str,
        binary_content: Optional[bytes],
        file_extension: str,
        output_dir: str
    ) -> str:
        """Save fetched content to file.
        
        Args:
            url: Source URL
            content: Text content
            binary_content: Binary content (for PDFs, etc.)
            file_extension: File extension
            output_dir: Output directory
            
        Returns:
            Path to saved file
        """
        output_path = Path(output_dir)
        await asyncio.to_thread(output_path.mkdir, parents=True, exist_ok=True)
        
        # Generate filename from URL
        parsed_url = urlparse(url)
        filename = parsed_url.path.split("/")[-1] or parsed_url.netloc.replace(".", "_")
        
        # Clean filename
        filename = re.sub(r'[^\w\-_\.]', '_', filename)
        if not filename.endswith(file_extension):
            filename += file_extension
        
        # Add timestamp if file exists
        file_path = output_path / filename
        if await asyncio.to_thread(file_path.exists):
            from datetime import datetime
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            name_parts = file_path.stem, timestamp, file_path.suffix
            filename = f"{name_parts[0]}_{name_parts[1]}{name_parts[2]}"
            file_path = output_path / filename
        
        # Save content
        if binary_content:
            await asyncio.to_thread(file_path.write_bytes, binary_content)
        else:
            await asyncio.to_thread(file_path.write_text, content, encoding="utf-8")
        
        logger.info(f"Saved content to: {file_path}")
        return str(file_path)
    
    async def __aenter__(self):
        """Async context manager entry."""
        await self._create_client()
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit."""
        await self._close_client()


