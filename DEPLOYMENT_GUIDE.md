# ACPC Deployment Guide

Comprehensive guide for deploying the ACPC platform to production.

## 📋 Pre-Deployment Checklist

Before deploying to production:

- [ ] Run full test suite on both backend and frontend
- [ ] Update all dependencies to latest stable versions
- [ ] Configure environment variables
- [ ] Set up database backups
- [ ] Enable HTTPS/SSL
- [ ] Configure domain name
- [ ] Set up monitoring and logging
- [ ] Plan database migration strategy
- [ ] Test API endpoints thoroughly
- [ ] Verify all pages work on target devices
- [ ] Document deployment process

---

## 🔐 Security Configuration

### Backend Security

1. **Environment Variables** - Create `.env` file:
```env
# Database
DATABASE_URL=sqlite:///./app.db  # or use PostgreSQL for production
ENVIRONMENT=production

# JWT Configuration
JWT_SECRET=your_super_secret_key_change_this_in_production_min_32_chars
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7

# CORS (restrict to your domain)
CORS_ORIGINS=["https://yourdomain.com", "https://www.yourdomain.com"]

# API Keys
CODEFORCES_API_TIMEOUT=5  # seconds
```

2. **Password Requirements**:
   - Minimum 8 characters
   - Mix of uppercase, lowercase, numbers
   - Update Argon2id settings in `app/utils/auth.py` for production

3. **Database Security**:
   - Use PostgreSQL instead of SQLite for production
   - Enable database encryption at rest
   - Regular backups (daily minimum)
   - Database user with limited permissions

4. **API Security**:
   - Enable HTTPS only
   - Implement rate limiting
   - Add request size limits
   - Monitor for suspicious activity

### Frontend Security

1. **Update API URL**:
```typescript
// frontend/src/api/client.ts
const API_BASE_URL = 'https://api.yourdomain.com';  // Use HTTPS
```

2. **Content Security Policy** - Add to `index.html`:
```html
<meta http-equiv="Content-Security-Policy" 
      content="default-src 'self'; script-src 'self' 'wasm-unsafe-eval'; style-src 'self' 'unsafe-inline';">
```

3. **Secure Headers**:
```
X-Content-Type-Options: nosniff
X-Frame-Options: DENY
X-XSS-Protection: 1; mode=block
Referrer-Policy: strict-origin-when-cross-origin
```

---

## 🗄️ Database Migration

### From SQLite to PostgreSQL (Recommended for Production)

1. **Install PostgreSQL**:
```bash
# macOS
brew install postgresql
# Ubuntu
sudo apt-get install postgresql postgresql-contrib
```

2. **Update backend dependencies**:
```bash
cd backend
pip install psycopg2-binary
```

3. **Update DATABASE_URL**:
```env
DATABASE_URL=postgresql://username:password@localhost/acpc_db
```

4. **Migrate Data** (if needed):
```bash
# SQLAlchemy handles schema creation automatically
# If migrating from existing SQLite:
# 1. Export SQLite data
# 2. Create PostgreSQL tables
# 3. Import data
# 4. Update DATABASE_URL in .env
```

---

## 🚀 Backend Deployment

### Option 1: Docker (Recommended)

1. **Create Dockerfile**:
```dockerfile
FROM python:3.12-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements
COPY backend/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application
COPY backend/app ./app

# Create non-root user
RUN useradd -m -u 1000 appuser && chown -R appuser:appuser /app
USER appuser

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

2. **Create docker-compose.yml**:
```yaml
version: '3.8'

services:
  backend:
    build: .
    ports:
      - "8000:8000"
    environment:
      - DATABASE_URL=postgresql://postgres:password@db:5432/acpc
      - JWT_SECRET=${JWT_SECRET}
      - ENVIRONMENT=production
    depends_on:
      - db
    volumes:
      - ./backend:/app

  db:
    image: postgres:15
    environment:
      - POSTGRES_DB=acpc
      - POSTGRES_PASSWORD=password
    volumes:
      - postgres_data:/var/lib/postgresql/data

  frontend:
    build:
      context: .
      dockerfile: frontend.Dockerfile
    ports:
      - "3000:3000"
    depends_on:
      - backend

volumes:
  postgres_data:
```

3. **Build and Run**:
```bash
docker-compose build
docker-compose up -d
```

### Option 2: Traditional VPS Deployment

1. **Install Dependencies**:
```bash
python3.12 -m venv venv
source venv/bin/activate  # or `venv\Scripts\activate` on Windows
pip install -r requirements.txt
pip install gunicorn
```

2. **Create Systemd Service** (`/etc/systemd/system/acpc-backend.service`):
```ini
[Unit]
Description=ACPC Backend FastAPI
After=network.target

[Service]
Type=notify
User=www-data
WorkingDirectory=/var/www/acpc/backend
Environment="PATH=/var/www/acpc/venv/bin"
ExecStart=/var/www/acpc/venv/bin/gunicorn \
    app.main:app \
    --workers 4 \
    --worker-class uvicorn.workers.UvicornWorker \
    --bind 0.0.0.0:8000

[Install]
WantedBy=multi-user.target
```

3. **Start Service**:
```bash
sudo systemctl enable acpc-backend
sudo systemctl start acpc-backend
```

### Option 3: Platform-as-a-Service (PaaS)

**Heroku**:
```bash
heroku create acpc-api
heroku buildpacks:add heroku/python
heroku config:set JWT_SECRET=your_secret
git push heroku main
```

**Railway/Render**:
- Connect GitHub repo
- Set environment variables
- Auto-deploy on push

---

## 🌐 Frontend Deployment

### Option 1: Vercel (Easiest for Vite)

```bash
# Install Vercel CLI
npm i -g vercel

# Deploy
cd frontend
vercel --prod
```

Configure `vercel.json`:
```json
{
  "buildCommand": "npm run build",
  "outputDirectory": "dist",
  "env": {
    "VITE_API_URL": "@api_url"
  }
}
```

### Option 2: Netlify

```bash
npm i -g netlify-cli

cd frontend
netlify deploy --prod --dir=dist
```

Create `netlify.toml`:
```toml
[build]
command = "npm run build"
publish = "dist"

[[redirects]]
from = "/*"
to = "/index.html"
status = 200

[dev]
command = "npm run dev"
port = 3000
```

### Option 3: AWS S3 + CloudFront

```bash
cd frontend
npm run build

# Upload to S3
aws s3 sync dist/ s3://your-bucket-name --delete

# Invalidate CloudFront
aws cloudfront create-invalidation --distribution-id XXXXX --paths "/*"
```

### Option 4: Traditional Web Server

**Nginx Configuration**:
```nginx
server {
    listen 80;
    server_name yourdomain.com www.yourdomain.com;
    
    # Redirect HTTP to HTTPS
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl http2;
    server_name yourdomain.com www.yourdomain.com;
    
    ssl_certificate /etc/letsencrypt/live/yourdomain.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/yourdomain.com/privkey.pem;
    
    root /var/www/acpc/frontend/dist;
    index index.html;
    
    # Gzip compression
    gzip on;
    gzip_types text/plain text/css application/json application/javascript text/xml application/xml;
    
    location / {
        try_files $uri $uri/ /index.html;
    }
    
    location /api {
        proxy_pass http://localhost:8000;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_cache_bypass $http_upgrade;
    }
}
```

---

## 🔒 SSL/HTTPS Setup

### Using Let's Encrypt (Free)

```bash
sudo apt-get install certbot python3-certbot-nginx

sudo certbot certonly --nginx -d yourdomain.com -d www.yourdomain.com

# Auto-renew
sudo systemctl enable certbot.timer
```

---

## 📊 Monitoring & Logging

### Backend Logging

Update `app/main.py`:
```python
import logging
from logging.handlers import RotatingFileHandler

# Configure logging
log_handler = RotatingFileHandler(
    'logs/app.log',
    maxBytes=10485760,  # 10MB
    backupCount=10
)
logging.getLogger().addHandler(log_handler)
logging.getLogger().setLevel(logging.INFO)
```

### Application Performance Monitoring (APM)

**Sentry (Error Tracking)**:
```bash
pip install sentry-sdk
```

```python
import sentry_sdk

sentry_sdk.init(
    dsn="https://xxxxx@sentry.io/xxxxx",
    environment="production",
    traces_sample_rate=0.1
)
```

**New Relic/DataDog** - Alternative options with more features

### Uptime Monitoring

- **UptimeRobot** - Free tier available
- **Pingdom** - Commercial service
- **Healthchecks.io** - Lightweight option

---

## 📈 Performance Optimization

### Backend Optimization

1. **Enable Caching**:
```python
from fastapi_cache2 import FastAPICache2
from fastapi_cache2.backends.redis import RedisBackend
from aioredis import create_redis_pool

# Cache leaderboard for 5 minutes
@app.get("/leaderboard")
@cached(expire=300)
async def get_leaderboard(...):
    ...
```

2. **Database Optimization**:
   - Add indexes on frequently queried columns
   - Use connection pooling
   - Regular VACUUM/ANALYZE (PostgreSQL)

3. **API Response Compression**:
   - Already enabled via CORS middleware
   - Ensure gzip compression on server

### Frontend Optimization

1. **Code Splitting**:
   - Already done via React Router
   - Monitor bundle size: `npm run build -- --report`

2. **Caching Strategy**:
   - Set cache headers for static assets
   - Service Worker for offline support

3. **Image Optimization**:
   - Already using base64 for graphs
   - Consider WebP format for other images

---

## 🧪 Pre-Production Testing

### Load Testing

```bash
# Using Apache Bench
ab -n 1000 -c 10 https://yourdomain.com/

# Using wrk
wrk -t4 -c100 -d30s https://yourdomain.com/
```

### API Testing

```bash
# Using Postman or Bruno
# Test all endpoints with realistic data loads
```

### User Acceptance Testing (UAT)

- [ ] Registration and login flows
- [ ] Leaderboard updates with multiple users
- [ ] Comparison with various user combinations
- [ ] Problem suggestions accuracy
- [ ] Mobile responsiveness on various devices
- [ ] Cross-browser compatibility

---

## 📋 Deployment Checklist

### Pre-Deployment
- [ ] All tests passing
- [ ] Code reviewed
- [ ] Dependencies updated
- [ ] Environment variables configured
- [ ] Database backup created
- [ ] SSL certificate ready
- [ ] Domain configured
- [ ] API endpoints tested
- [ ] Database migrations ready
- [ ] Backup rollback plan documented

### Deployment Day
- [ ] Stop old services
- [ ] Backup current data
- [ ] Deploy backend
- [ ] Run database migrations
- [ ] Test backend endpoints
- [ ] Deploy frontend
- [ ] Verify frontend-backend communication
- [ ] Test critical user flows
- [ ] Monitor error logs
- [ ] Notify users of deployment

### Post-Deployment
- [ ] Monitor error rates
- [ ] Check server resource usage
- [ ] Verify all features working
- [ ] Monitor user reports
- [ ] Set up monitoring alerts
- [ ] Document any issues
- [ ] Plan follow-up maintenance

---

## 🚨 Troubleshooting Production Issues

### Backend Down
```bash
# Check service status
sudo systemctl status acpc-backend

# View logs
sudo journalctl -u acpc-backend -f

# Restart service
sudo systemctl restart acpc-backend
```

### Database Issues
```bash
# PostgreSQL
sudo systemctl status postgresql

# Check connections
psql -U postgres -d acpc -c "SELECT count(*) FROM pg_stat_activity;"

# Restart if needed
sudo systemctl restart postgresql
```

### API Errors
- Check backend logs for stack traces
- Verify API keys and tokens
- Ensure database is accessible
- Check environment variables

### Frontend Issues
- Clear browser cache
- Check browser console for errors
- Verify API URL is correct
- Test on different browsers

---

## 🔄 Continuous Deployment (CI/CD)

### GitHub Actions Example

Create `.github/workflows/deploy.yml`:
```yaml
name: Deploy to Production

on:
  push:
    branches: [main]

jobs:
  backend:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - name: Deploy backend
        run: |
          ssh user@server 'cd /var/www/acpc && git pull && pip install -r requirements.txt'
  
  frontend:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - name: Build frontend
        run: cd frontend && npm ci && npm run build
      - name: Deploy to Vercel
        run: vercel --prod
```

---

## 📞 Support & Maintenance

### Regular Maintenance Tasks

- [ ] **Daily**: Monitor logs, check error rates
- [ ] **Weekly**: Review user feedback, check performance
- [ ] **Monthly**: Security updates, dependency updates
- [ ] **Quarterly**: Major feature releases, infrastructure review

### Backup & Disaster Recovery

```bash
# Daily database backup
0 2 * * * pg_dump acpc > /backups/acpc_$(date +\%Y\%m\%d).sql

# Weekly full server backup
0 3 * * 0 tar -czf /backups/acpc_$(date +\%Y\%m\%d).tar.gz /var/www/acpc
```

---

## 🎉 Deployment Complete!

Your ACPC platform is now live in production!

**Important**:
- Monitor closely for first 24 hours
- Keep backup of pre-deployment state
- Have rollback plan ready
- Document any issues encountered

---

**Last Updated**: February 2025
**Version**: 1.0.0
