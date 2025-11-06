# Production Deployment Guide

## Overview

This guide covers deploying Agentic-Ops to production environments.

## Prerequisites

- Linux server (Ubuntu 22.04+ recommended)
- Docker & Docker Compose installed
- Domain name configured
- SSL certificates
- Firewall configured
- Sufficient resources (see requirements below)

## System Requirements

### Minimum (Small workloads)
- **CPU**: 4 cores
- **RAM**: 8 GB
- **Storage**: 50 GB SSD
- **Network**: 100 Mbps

### Recommended (Production)
- **CPU**: 8+ cores
- **RAM**: 16+ GB
- **Storage**: 200+ GB SSD
- **Network**: 1 Gbps

## Step 1: Server Setup

### Update System

```bash
sudo apt update && sudo apt upgrade -y
```

### Install Docker

```bash
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh
sudo usermod -aG docker $USER
```

### Install Docker Compose

```bash
sudo curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
sudo chmod +x /usr/local/bin/docker-compose
```

## Step 2: Application Setup

### Clone Repository

```bash
cd /opt
sudo git clone https://github.com/yourusername/agentic-ops.git
cd agentic-ops
sudo chown -R $USER:$USER .
```

### Configure Environment

```bash
cp .env.example .env
nano .env
```

**Production Settings**:

```bash
# Application
APP_ENV=production
DEBUG=false
LOG_LEVEL=INFO

# Security
SECRET_KEY=$(openssl rand -base64 32)

# API Keys
ANTHROPIC_API_KEY=your-production-key
OPENAI_API_KEY=your-production-key

# Database (use strong passwords)
DATABASE_URL=postgresql+asyncpg://agentic:STRONG_PASSWORD@postgres:5432/agentic_ops
DATABASE_URL_SYNC=postgresql://agentic:STRONG_PASSWORD@postgres:5432/agentic_ops

# S3/MinIO (use strong credentials)
S3_ACCESS_KEY=your-secure-key
S3_SECRET_KEY=your-secure-secret

# Vault (generate secure token)
VAULT_TOKEN=$(openssl rand -hex 16)

# Monitoring
ALERT_EMAIL=ops@yourcompany.com
ALERT_SLACK_WEBHOOK=your-webhook-url
```

## Step 3: Production Docker Compose

Create `docker-compose.prod.yml`:

```yaml
version: '3.8'

services:
  backend:
    build:
      context: ./backend
      dockerfile: Dockerfile
    container_name: agentic-ops-backend
    restart: always
    environment:
      - APP_ENV=production
    env_file:
      - .env
    ports:
      - "8000:8000"
    depends_on:
      - postgres
      - redis
      - qdrant
    networks:
      - agentic-ops-network

  frontend:
    build:
      context: ./frontend
      dockerfile: Dockerfile
    container_name: agentic-ops-frontend
    restart: always
    ports:
      - "3000:80"
    depends_on:
      - backend
    networks:
      - agentic-ops-network

  nginx:
    image: nginx:alpine
    container_name: agentic-ops-nginx
    restart: always
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./infrastructure/nginx/nginx.conf:/etc/nginx/nginx.conf
      - ./infrastructure/nginx/ssl:/etc/nginx/ssl
    depends_on:
      - backend
      - frontend
    networks:
      - agentic-ops-network

  # Include all services from docker-compose.yml
  postgres:
    # ... same as development
  qdrant:
    # ... same as development
  # ... etc

networks:
  agentic-ops-network:
    driver: bridge
```

## Step 4: Create Dockerfiles

### Backend Dockerfile

`backend/Dockerfile`:

```dockerfile
FROM python:3.11-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements and install
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application
COPY . .

# Create non-root user
RUN useradd -m -u 1000 appuser && chown -R appuser:appuser /app
USER appuser

# Expose port
EXPOSE 8000

# Run application
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "4"]
```

### Frontend Dockerfile

`frontend/Dockerfile`:

```dockerfile
FROM node:18-alpine AS build

WORKDIR /app

# Copy package files
COPY package*.json ./

# Install dependencies
RUN npm ci

# Copy source
COPY . .

# Build
RUN npm run build

# Production image
FROM nginx:alpine

# Copy built files
COPY --from=build /app/dist /usr/share/nginx/html

# Copy nginx config
COPY nginx.conf /etc/nginx/conf.d/default.conf

EXPOSE 80

CMD ["nginx", "-g", "daemon off;"]
```

## Step 5: Nginx Configuration

`infrastructure/nginx/nginx.conf`:

```nginx
upstream backend {
    server backend:8000;
}

upstream frontend {
    server frontend:80;
}

server {
    listen 80;
    server_name your-domain.com;

    # Redirect to HTTPS
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl http2;
    server_name your-domain.com;

    ssl_certificate /etc/nginx/ssl/cert.pem;
    ssl_certificate_key /etc/nginx/ssl/key.pem;

    # API
    location /api/ {
        proxy_pass http://backend;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }

    # WebSocket
    location /api/v1/tasks/ {
        proxy_pass http://backend;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
        proxy_set_header Host $host;
    }

    # Frontend
    location / {
        proxy_pass http://frontend;
        proxy_set_header Host $host;
    }
}
```

## Step 6: SSL Certificates

### Option 1: Let's Encrypt (Recommended)

```bash
sudo apt install certbot python3-certbot-nginx
sudo certbot --nginx -d your-domain.com
```

### Option 2: Custom Certificates

```bash
mkdir -p infrastructure/nginx/ssl
# Copy your certificates
cp /path/to/cert.pem infrastructure/nginx/ssl/
cp /path/to/key.pem infrastructure/nginx/ssl/
```

## Step 7: Database Migrations

```bash
# Run migrations in backend container
docker-compose -f docker-compose.prod.yml run backend alembic upgrade head
```

## Step 8: Start Services

```bash
docker-compose -f docker-compose.prod.yml up -d
```

### Verify Services

```bash
docker-compose -f docker-compose.prod.yml ps
docker-compose -f docker-compose.prod.yml logs -f
```

## Step 9: Firewall Configuration

```bash
# Allow HTTP and HTTPS
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp

# Allow SSH
sudo ufw allow 22/tcp

# Enable firewall
sudo ufw enable
```

## Step 10: Backup Strategy

### Database Backups

Create `scripts/backup-db.sh`:

```bash
#!/bin/bash
BACKUP_DIR="/backups/postgres"
DATE=$(date +%Y%m%d_%H%M%S)

mkdir -p $BACKUP_DIR

docker exec agentic-ops-postgres pg_dump -U agentic agentic_ops | \
    gzip > $BACKUP_DIR/backup_$DATE.sql.gz

# Keep last 30 days
find $BACKUP_DIR -name "backup_*.sql.gz" -mtime +30 -delete
```

### S3 Snapshots

Snapshots are already in MinIO/S3. Configure S3 lifecycle policies:

```bash
# Set retention policy
aws s3api put-bucket-lifecycle-configuration \
    --bucket agentic-ops-snapshots \
    --lifecycle-configuration file://lifecycle.json
```

### Schedule Backups

```bash
# Add to crontab
crontab -e

# Daily database backup at 2 AM
0 2 * * * /opt/agentic-ops/scripts/backup-db.sh
```

## Step 11: Monitoring

### Access Monitoring UIs

- **Grafana**: https://your-domain.com:3001
- **Prometheus**: https://your-domain.com:9090

### Configure Alerts

Edit `infrastructure/monitoring/prometheus.yml` to add alert rules.

### Log Aggregation

Consider setting up:
- ELK Stack (Elasticsearch, Logstash, Kibana)
- Datadog
- Splunk

## Step 12: Security Hardening

### Update Passwords

```bash
# Change default passwords in .env
# - PostgreSQL
# - RabbitMQ
# - MinIO
# - Grafana
```

### Enable 2FA

Configure 2FA for:
- Grafana admin
- Cloud provider accounts
- VCS repositories

### Secrets Management

Use Vault for all secrets:

```bash
# Store in Vault
vault kv put secret/agentic-ops/anthropic api_key=xxx
vault kv put secret/agentic-ops/openai api_key=yyy
```

Update code to read from Vault instead of environment variables.

### Network Segmentation

- Backend services on private network
- Only expose Nginx to public
- Use VPN for admin access

## Step 13: Performance Tuning

### Database

```sql
-- Increase connection pool
ALTER SYSTEM SET max_connections = 200;

-- Enable query caching
ALTER SYSTEM SET shared_buffers = '4GB';
ALTER SYSTEM SET effective_cache_size = '12GB';
```

### Backend

Adjust worker count in Dockerfile:

```bash
CMD ["uvicorn", "app.main:app", "--workers", "8"]
```

### Redis Caching

Enable caching for frequently accessed data:

```python
# In code, use Redis for caching
@cache.memoize(timeout=300)
async def get_patterns():
    ...
```

## Maintenance

### Update Application

```bash
cd /opt/agentic-ops
git pull
docker-compose -f docker-compose.prod.yml build
docker-compose -f docker-compose.prod.yml up -d
```

### Check Logs

```bash
docker-compose -f docker-compose.prod.yml logs -f backend
docker-compose -f docker-compose.prod.yml logs -f frontend
```

### Restart Services

```bash
docker-compose -f docker-compose.prod.yml restart
```

## Troubleshooting

### High Memory Usage

```bash
# Check container stats
docker stats

# Restart specific service
docker-compose -f docker-compose.prod.yml restart backend
```

### Database Performance

```sql
-- Check slow queries
SELECT * FROM pg_stat_statements
ORDER BY total_time DESC LIMIT 10;

-- Analyze and vacuum
VACUUM ANALYZE;
```

### Failed Deployments

```bash
# Rollback to previous version
git checkout <previous-commit>
docker-compose -f docker-compose.prod.yml build
docker-compose -f docker-compose.prod.yml up -d
```

## Production Checklist

- [ ] Environment variables configured
- [ ] Strong passwords set
- [ ] SSL certificates installed
- [ ] Firewall configured
- [ ] Database migrations run
- [ ] Backups scheduled
- [ ] Monitoring configured
- [ ] Alerts configured
- [ ] Logs aggregated
- [ ] Security hardened
- [ ] Performance tuned
- [ ] Documentation updated
- [ ] Team trained
- [ ] Disaster recovery plan documented

## Support

For production support:
- Check logs first
- Review monitoring dashboards
- Consult documentation
- Contact DevOps team
