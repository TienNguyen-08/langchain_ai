"""Memory Manager for Multi-Agent RAG - Short-term and Long-term Memory."""

import json
import os
from typing import List, Dict, Any, Optional
from datetime import datetime


class ShortTermMemory:
    """Short-term memory for recent conversation context."""
    
    def __init__(self, max_turns: int = 10):
        """Initialize short-term memory.
        
        Args:
            max_turns: Maximum number of conversation turns to keep
        """
        self.max_turns = max_turns
        self.memory: List[Dict[str, Any]] = []
    
    def add(self, role: str, content: str, metadata: Optional[Dict[str, Any]] = None):
        """Add a memory entry.
        
        Args:
            role: Role of the speaker (user, assistant, etc.)
            content: Content of the message
            metadata: Optional metadata
        """
        entry = {
            "role": role,
            "content": content,
            "timestamp": datetime.now().isoformat(),
            "metadata": metadata or {}
        }
        self.memory.append(entry)
        
        # Keep only recent turns
        if len(self.memory) > self.max_turns:
            self.memory = self.memory[-self.max_turns:]
    
    def get_context(self, n_turns: Optional[int] = None) -> List[Dict[str, Any]]:
        """Get recent context.
        
        Args:
            n_turns: Number of turns to retrieve (default: all)
            
        Returns:
            List of recent memory entries
        """
        n = n_turns or self.max_turns
        return self.memory[-n:] if len(self.memory) > n else self.memory
    
    def clear(self):
        """Clear short-term memory."""
        self.memory = []


class LongTermMemory:
    """Long-term memory for persistent knowledge."""
    
    def __init__(self, storage_path: str = "./storage/memory"):
        """Initialize long-term memory.
        
        Args:
            storage_path: Path to store persistent memory
        """
        self.storage_path = storage_path
        os.makedirs(storage_path, exist_ok=True)
        self.memory_file = os.path.join(storage_path, "long_term_memory.json")
        self.memory: Dict[str, Any] = self._load()
    
    def _load(self) -> Dict[str, Any]:
        """Load long-term memory from disk.
        
        Returns:
            Loaded memory dictionary
        """
        if os.path.exists(self.memory_file):
            try:
                with open(self.memory_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception as e:
                print(f"Error loading long-term memory: {e}")
                return {"facts": [], "preferences": {}, "learned_patterns": []}
        return {"facts": [], "preferences": {}, "learned_patterns": []}
    
    def _save(self):
        """Save long-term memory to disk."""
        try:
            with open(self.memory_file, 'w', encoding='utf-8') as f:
                json.dump(self.memory, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"Error saving long-term memory: {e}")
    
    def add_fact(self, fact: str, source: Optional[str] = None):
        """Add a learned fact.
        
        Args:
            fact: Fact to remember
            source: Source of the fact
        """
        if "facts" not in self.memory:
            self.memory["facts"] = []
        self.memory["facts"].append({
            "fact": fact,
            "source": source,
            "timestamp": datetime.now().isoformat()
        })
        self._save()
    
    def get_relevant_facts(self, query: str) -> List[str]:
        """Get relevant facts for a query (simple keyword matching).
        
        Args:
            query: Query to match against facts
            
        Returns:
            List of relevant facts
        """
        # In production, use semantic search
        query_lower = query.lower()
        relevant = []
        for fact_entry in self.memory.get("facts", []):
            fact_text = fact_entry.get("fact", "").lower()
            if query_lower in fact_text or any(word in fact_text for word in query_lower.split()):
                relevant.append(fact_entry["fact"])
        return relevant[:5]  # Return top 5 relevant facts
    
    def add_preference(self, key: str, value: Any):
        """Add a user preference.
        
        Args:
            key: Preference key
            value: Preference value
        """
        if "preferences" not in self.memory:
            self.memory["preferences"] = {}
        self.memory["preferences"][key] = value
        self._save()
    
    def get_preference(self, key: str, default: Any = None) -> Any:
        """Get a user preference.
        
        Args:
            key: Preference key
            default: Default value if not found
            
        Returns:
            Preference value or default
        """
        return self.memory.get("preferences", {}).get(key, default)


class MemoryManager:
    """Manages both short-term and long-term memory."""
    
    def __init__(self, storage_path: str = "./storage/memory"):
        """Initialize memory manager.
        
        Args:
            storage_path: Path for long-term memory storage
        """
        self.short_term = ShortTermMemory()
        self.long_term = LongTermMemory(storage_path)
    
    def add_interaction(self, role: str, content: str, metadata: Optional[Dict[str, Any]] = None):
        """Add interaction to short-term memory.
        
        Args:
            role: Role of the speaker
            content: Content of the message
            metadata: Optional metadata
        """
        self.short_term.add(role, content, metadata)
    
    def get_context(self, query: Optional[str] = None) -> Dict[str, Any]:
        """Get combined memory context.
        
        Args:
            query: Optional query to get relevant long-term facts
            
        Returns:
            Dictionary with short-term and long-term context
        """
        context = {
            "short_term": self.short_term.get_context(),
            "long_term_facts": []
        }
        
        if query:
            context["long_term_facts"] = self.long_term.get_relevant_facts(query)
        
        return context
    
    def clear_short_term(self):
        """Clear short-term memory."""
        self.short_term.clear()



