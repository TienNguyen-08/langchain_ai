# Deployment Guide - Automated Q&A System

## Document Overview

This guide provides step-by-step instructions for deploying the Automated Q&A System in various environments, including local development, staging, and production.

**Version**: 1.0  
**Last Updated**: [Current Date]  
**Status**: Planning Phase

---

## Prerequisites

### System Requirements

- **Python**: 3.11 or higher
- **Operating System**: Linux, macOS, or Windows
- **Memory**: Minimum 4GB RAM (8GB+ recommended)
- **Storage**: 10GB+ free space (depends on document corpus size)
- **CPU**: 2+ cores recommended

### Required Services

- **Vector Database**: Qdrant (local or cloud)
- **LLM Provider**: OpenAI, Anthropic, or Google (API access)
- **Optional**: Google Drive API, Microsoft Graph API (for cloud sync)

---

## Deployment Options

### Option 1: Local Development
- Single machine setup
- All services local
- Good for development and testing

### Option 2: Docker Deployment
- Containerized services
- Easy to deploy and scale
- Recommended for staging/production

### Option 3: Cloud Deployment
- Deploy to cloud platform (AWS, GCP, Azure)
- Scalable and managed services
- Recommended for production

---

## 1. Local Development Setup

### 1.1 Environment Setup

```bash
# Clone repository
git clone <repository-url>
cd langchain-chatbot

# Create virtual environment
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install dependencies
pip install -e .
pip install -e ".[dev]"  # For development dependencies
```

### 1.2 Environment Variables

Create `.env` file:

```bash
# LLM Provider (choose one)
GOOGLE_API_KEY=your-google-api-key
# OR
OPENAI_API_KEY=your-openai-api-key
# OR
ANTHROPIC_API_KEY=your-anthropic-api-key

# Vector Database
QDRANT_HOST=localhost
QDRANT_PORT=6333
QDRANT_COLLECTION=corporate_documents

# Storage
STORAGE_PATH=./storage

# Optional: Cloud Storage
GOOGLE_DRIVE_CLIENT_ID=your-client-id
GOOGLE_DRIVE_CLIENT_SECRET=your-client-secret
MICROSOFT_CLIENT_ID=your-client-id
MICROSOFT_CLIENT_SECRET=your-client-secret
```

### 1.3 Install Vector Database

#### Option A: Qdrant (Recommended)

```bash
# Using Docker
docker run -p 6333:6333 -p 6334:6334 qdrant/qdrant

# Or install locally
# Download from https://github.com/qdrant/qdrant/releases
```

#### Option B: Chroma (Simple)

```bash
pip install chromadb
# No separate service needed (embedded)
```

### 1.4 Run Application

```bash
# Interactive mode
python -m langchain_chatbot.main

# With options
python -m langchain_chatbot.main \
    --provider google \
    --model gemini-1.5-pro \
    --storage ./storage
```

### 1.5 Verify Installation

```bash
# Run tests
pytest tests/

# Check services
python -c "from langchain_chatbot.tools.vectordb_tool import VectorDBTool; print('Vector DB OK')"
```

---

## 2. Docker Deployment

### 2.1 Dockerfile

```dockerfile
# Dockerfile
FROM python:3.11-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    tesseract-ocr \
    libtesseract-dev \
    poppler-utils \
    && rm -rf /var/lib/apt/lists/*

# Copy project files
COPY pyproject.toml ./
COPY src/ ./src/

# Install Python dependencies
RUN pip install --no-cache-dir -e .

# Set environment variables
ENV PYTHONUNBUFFERED=1
ENV STORAGE_PATH=/app/storage

# Create storage directory
RUN mkdir -p /app/storage

# Expose port (if API server)
EXPOSE 8000

# Run application
CMD ["python", "-m", "langchain_chatbot.main"]
```

### 2.2 Docker Compose

```yaml
# docker-compose.yml
version: '3.8'

services:
  chatbot:
    build: .
    container_name: langchain-chatbot
    environment:
      - GOOGLE_API_KEY=${GOOGLE_API_KEY}
      - QDRANT_HOST=qdrant
      - QDRANT_PORT=6333
      - STORAGE_PATH=/app/storage
    volumes:
      - ./storage:/app/storage
      - ./.env:/app/.env
    depends_on:
      - qdrant
    ports:
      - "8000:8000"
    restart: unless-stopped

  qdrant:
    image: qdrant/qdrant:latest
    container_name: qdrant
    ports:
      - "6333:6333"
      - "6334:6334"
    volumes:
      - qdrant_storage:/qdrant/storage
    restart: unless-stopped

volumes:
  qdrant_storage:
```

### 2.3 Deploy with Docker Compose

```bash
# Build and start services
docker-compose up -d

# View logs
docker-compose logs -f chatbot

# Stop services
docker-compose down

# Rebuild after changes
docker-compose up -d --build
```

---

## 3. Production Deployment

### 3.1 Pre-Deployment Checklist

- [ ] All tests passing
- [ ] Environment variables configured
- [ ] Vector database set up
- [ ] Storage directory configured
- [ ] API keys secured
- [ ] Backup strategy in place
- [ ] Monitoring configured
- [ ] Logging configured

### 3.2 AWS Deployment

#### Option A: EC2 Instance

```bash
# 1. Launch EC2 instance (Ubuntu 22.04)
# 2. Install dependencies
sudo apt-get update
sudo apt-get install -y python3.11 python3-pip docker.io docker-compose

# 3. Clone repository
git clone <repository-url>
cd langchain-chatbot

# 4. Set up environment
cp .env.example .env
# Edit .env with production values

# 5. Deploy with Docker Compose
docker-compose -f docker-compose.prod.yml up -d
```

#### Option B: ECS/Fargate

```bash
# 1. Build Docker image
docker build -t langchain-chatbot:latest .

# 2. Push to ECR
aws ecr get-login-password --region us-east-1 | \
    docker login --username AWS --password-stdin <account-id>.dkr.ecr.us-east-1.amazonaws.com
docker tag langchain-chatbot:latest <account-id>.dkr.ecr.us-east-1.amazonaws.com/langchain-chatbot:latest
docker push <account-id>.dkr.ecr.us-east-1.amazonaws.com/langchain-chatbot:latest

# 3. Deploy to ECS (use AWS Console or CLI)
```

### 3.3 Google Cloud Platform Deployment

#### Using Cloud Run

```bash
# 1. Build and push to GCR
gcloud builds submit --tag gcr.io/<project-id>/langchain-chatbot

# 2. Deploy to Cloud Run
gcloud run deploy langchain-chatbot \
    --image gcr.io/<project-id>/langchain-chatbot \
    --platform managed \
    --region us-central1 \
    --set-env-vars GOOGLE_API_KEY=<key>,QDRANT_HOST=<host>
```

### 3.4 Azure Deployment

#### Using Azure Container Instances

```bash
# 1. Build and push to ACR
az acr build --registry <registry-name> --image langchain-chatbot:latest .

# 2. Deploy to ACI
az container create \
    --resource-group <resource-group> \
    --name langchain-chatbot \
    --image <registry-name>.azurecr.io/langchain-chatbot:latest \
    --environment-variables GOOGLE_API_KEY=<key>
```

---

## 4. Configuration Management

### 4.1 Production Configuration

```python
# config/production.py
import os

class ProductionConfig:
    """Production configuration."""
    
    # LLM Settings
    LLM_PROVIDER = os.getenv('LLM_PROVIDER', 'google')
    LLM_MODEL = os.getenv('LLM_MODEL', 'gemini-1.5-pro')
    
    # Vector DB
    QDRANT_HOST = os.getenv('QDRANT_HOST', 'localhost')
    QDRANT_PORT = int(os.getenv('QDRANT_PORT', 6333))
    QDRANT_COLLECTION = os.getenv('QDRANT_COLLECTION', 'corporate_documents')
    
    # Storage
    STORAGE_PATH = os.getenv('STORAGE_PATH', '/app/storage')
    
    # Performance
    MAX_CONCURRENT_QUERIES = int(os.getenv('MAX_CONCURRENT_QUERIES', 10))
    QUERY_TIMEOUT = int(os.getenv('QUERY_TIMEOUT', 30))
    
    # Security
    ALLOWED_FILE_TYPES = ['.pdf', '.docx', '.txt', '.xlsx']
    MAX_FILE_SIZE = 100 * 1024 * 1024  # 100MB
```

### 4.2 Environment-Specific Settings

```bash
# Development
STORAGE_PATH=./storage
LOG_LEVEL=DEBUG

# Staging
STORAGE_PATH=/app/storage
LOG_LEVEL=INFO

# Production
STORAGE_PATH=/app/storage
LOG_LEVEL=WARNING
ENABLE_MONITORING=true
```

---

## 5. Database Setup

### 5.1 Qdrant Setup

```python
# scripts/setup_qdrant.py
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams

client = QdrantClient(host="localhost", port=6333)

# Create collection
client.create_collection(
    collection_name="corporate_documents",
    vectors_config=VectorParams(
        size=384,  # Embedding dimension
        distance=Distance.COSINE
    )
)
```

### 5.2 Initialize Vector Database

```bash
# Run setup script
python scripts/setup_qdrant.py

# Verify
python -c "from qdrant_client import QdrantClient; \
    client = QdrantClient(); \
    print(client.get_collections())"
```

---

## 6. Monitoring and Logging

### 6.1 Logging Configuration

```python
# config/logging.py
import logging
import sys

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('app.log'),
        logging.StreamHandler(sys.stdout)
    ]
)
```

### 6.2 Monitoring Setup

#### Option A: Prometheus + Grafana

```yaml
# monitoring/prometheus.yml
scrape_configs:
  - job_name: 'langchain-chatbot'
    static_configs:
      - targets: ['localhost:8000']
```

#### Option B: Application Insights (Azure)

```python
# Add to application
from opencensus.ext.azure import metrics_exporter
exporter = metrics_exporter.new_metrics_exporter()
```

### 6.3 Key Metrics to Monitor

- Query response time
- Document processing time
- Vector DB query performance
- Error rates
- System resource usage (CPU, memory)
- API rate limits

---

## 7. Backup and Recovery

### 7.1 Backup Strategy

```bash
# Backup script
#!/bin/bash
# backup.sh

# Backup vector database
docker exec qdrant qdrant-backup --output /backup/qdrant_$(date +%Y%m%d).tar

# Backup storage
tar -czf /backup/storage_$(date +%Y%m%d).tar.gz /app/storage

# Backup metadata
cp /app/storage/metadata/document_index.json /backup/metadata_$(date +%Y%m%d).json
```

### 7.2 Recovery Procedure

```bash
# Restore vector database
docker exec -i qdrant qdrant-restore --input /backup/qdrant_20240101.tar

# Restore storage
tar -xzf /backup/storage_20240101.tar.gz -C /

# Restore metadata
cp /backup/metadata_20240101.json /app/storage/metadata/document_index.json
```

---

## 8. Security Hardening

### 8.1 API Key Security

- Store API keys in environment variables (never in code)
- Use secrets management (AWS Secrets Manager, Azure Key Vault)
- Rotate keys regularly
- Use least privilege principle

### 8.2 Network Security

- Use HTTPS for all external communications
- Implement firewall rules
- Use VPN for internal services
- Enable DDoS protection

### 8.3 Data Security

- Encrypt data at rest
- Encrypt data in transit (TLS)
- Implement access controls
- Regular security audits

---

## 9. Scaling

### 9.1 Horizontal Scaling

```yaml
# docker-compose.scale.yml
services:
  chatbot:
    deploy:
      replicas: 3
    environment:
      - QDRANT_HOST=qdrant
```

### 9.2 Load Balancing

```nginx
# nginx.conf
upstream chatbot {
    server chatbot1:8000;
    server chatbot2:8000;
    server chatbot3:8000;
}

server {
    listen 80;
    location / {
        proxy_pass http://chatbot;
    }
}
```

---

## 10. Troubleshooting

### 10.1 Common Issues

**Issue**: Vector DB connection failed
```bash
# Check Qdrant status
docker ps | grep qdrant
# Check logs
docker logs qdrant
```

**Issue**: API key not found
```bash
# Verify environment variable
echo $GOOGLE_API_KEY
# Check .env file
cat .env
```

**Issue**: Document processing fails
```bash
# Check OCR dependencies
tesseract --version
# Check file permissions
ls -la storage/
```

### 10.2 Debug Mode

```bash
# Enable debug logging
export LOG_LEVEL=DEBUG
python -m langchain_chatbot.main
```

---

## 11. Maintenance

### 11.1 Regular Maintenance Tasks

- Update dependencies monthly
- Review and rotate API keys
- Clean up old documents
- Optimize vector database
- Review logs for errors
- Backup data regularly

### 11.2 Update Procedure

```bash
# 1. Backup current deployment
./scripts/backup.sh

# 2. Pull latest code
git pull origin main

# 3. Update dependencies
pip install -e . --upgrade

# 4. Run migrations (if any)
python scripts/migrate.py

# 5. Restart services
docker-compose restart
```

---

## 12. Post-Deployment Verification

### 12.1 Health Checks

```bash
# Check application health
curl http://localhost:8000/health

# Check vector DB
curl http://localhost:6333/health

# Test query
python -c "
from langchain_chatbot.main import ChatbotApp
import asyncio
async def test():
    app = ChatbotApp()
    result = await app.process_message('Test query')
    print(result)
asyncio.run(test())
"
```

### 12.2 Smoke Tests

- Upload test document
- Query test document
- Verify answer quality
- Check source citations
- Verify error handling

---

## 13. Rollback Procedure

```bash
# 1. Stop current deployment
docker-compose down

# 2. Restore previous version
git checkout <previous-version-tag>

# 3. Restore backups
./scripts/restore.sh

# 4. Restart services
docker-compose up -d
```

---

## Appendix: Quick Reference

### Environment Variables

```bash
# Required
GOOGLE_API_KEY=...
QDRANT_HOST=localhost
QDRANT_PORT=6333

# Optional
STORAGE_PATH=./storage
LOG_LEVEL=INFO
MAX_CONCURRENT_QUERIES=10
```

### Docker Commands

```bash
# Build
docker build -t langchain-chatbot .

# Run
docker run -p 8000:8000 langchain-chatbot

# Compose
docker-compose up -d
docker-compose logs -f
docker-compose down
```

### Useful Scripts

```bash
# Setup
./scripts/setup.sh

# Backup
./scripts/backup.sh

# Restore
./scripts/restore.sh

# Health check
./scripts/health_check.sh
```

---

**End of Deployment Guide**

