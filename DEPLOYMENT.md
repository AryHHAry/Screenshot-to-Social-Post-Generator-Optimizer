# 🚀 Deployment Guide - Screenshot to Social Post Optimizer

Panduan lengkap untuk deploy aplikasi ke berbagai platform cloud.

---

## Daftar Isi
1. [Streamlit Cloud (Recommended)](#streamlit-cloud)
2. [Heroku](#heroku)
3. [Google Cloud Platform](#google-cloud-platform)
4. [AWS EC2](#aws-ec2)
5. [Docker Deployment](#docker-deployment)
6. [Troubleshooting](#troubleshooting)

---

## Streamlit Cloud

**Rekomendasi:** ✅ Paling mudah dan free untuk public apps

### Prerequisites
- GitHub account
- Streamlit Cloud account (gratis di streamlit.io/cloud)

### Step-by-Step

1. **Push Code ke GitHub**
   ```bash
   git init
   git add .
   git commit -m "Initial commit - Screenshot Optimizer"
   git branch -M main
   git remote add origin https://github.com/username/screenshot-optimizer.git
   git push -u origin main
   ```

2. **Login ke Streamlit Cloud**
   - Visit https://streamlit.io/cloud
   - Sign in dengan GitHub account
   - Click "New app"

3. **Configure Deployment**
   - Repository: `username/screenshot-optimizer`
   - Branch: `main`
   - Main file path: `app.py`
   - Python version: 3.10 (recommended)

4. **Advanced Settings** (Optional)
   - Secrets: Add jika ada API keys (future features)
   - Resources: Default cukup untuk MVP

5. **Deploy**
   - Click "Deploy!"
   - Wait 2-5 minutes untuk build
   - App akan live di: `https://[app-name].streamlit.app`

### Custom Domain (Optional)

Streamlit Cloud tidak support custom domains di free tier, tapi bisa:
- Upgrade ke Teams plan ($250/month)
- Atau gunakan redirect dari domain Anda

### Monitoring

- Dashboard di Streamlit Cloud menunjukkan:
  - App status
  - Resource usage
  - Error logs
  - User analytics

---

## Heroku

**Use Case:** Lebih control, support custom domains di free tier

### Prerequisites
- Heroku account (heroku.com)
- Heroku CLI installed

### Files Needed

1. **Procfile** (create di root folder)
   ```
   web: sh setup.sh && streamlit run app.py
   ```

2. **setup.sh** (create di root folder)
   ```bash
   mkdir -p ~/.streamlit/
   
   echo "\
   [server]\n\
   headless = true\n\
   port = $PORT\n\
   enableCORS = false\n\
   \n\
   [theme]\n\
   primaryColor = '#667eea'\n\
   backgroundColor = '#ffffff'\n\
   secondaryBackgroundColor = '#f7fafc'\n\
   textColor = '#1a202c'\n\
   " > ~/.streamlit/config.toml
   ```

3. **runtime.txt** (specify Python version)
   ```
   python-3.10.12
   ```

### Deployment Steps

```bash
# Login to Heroku
heroku login

# Create new app
heroku create screenshot-optimizer-app

# Add buildpack
heroku buildpacks:set heroku/python

# Deploy
git add .
git commit -m "Prepare for Heroku deployment"
git push heroku main

# Open app
heroku open

# View logs (for troubleshooting)
heroku logs --tail
```

### Custom Domain

```bash
# Add custom domain
heroku domains:add www.yourdomain.com

# Configure DNS
# Add CNAME record: www -> [app-name].herokuapp.com
```

### Scaling (If Needed)

```bash
# Check dynos
heroku ps

# Scale up
heroku ps:scale web=1

# For higher performance (paid)
heroku ps:resize web=standard-1x
```

---

## Google Cloud Platform

**Use Case:** Enterprise deployment, high availability

### Prerequisites
- GCP account dengan billing enabled
- Google Cloud SDK installed

### Deployment via Cloud Run

1. **Create Dockerfile** (root folder)
   ```dockerfile
   FROM python:3.10-slim
   
   WORKDIR /app
   
   COPY requirements.txt .
   RUN pip install --no-cache-dir -r requirements.txt
   
   COPY . .
   
   EXPOSE 8080
   
   CMD streamlit run app.py --server.port=8080 --server.address=0.0.0.0
   ```

2. **Build & Push Image**
   ```bash
   # Set project
   gcloud config set project YOUR_PROJECT_ID
   
   # Build image
   gcloud builds submit --tag gcr.io/YOUR_PROJECT_ID/screenshot-optimizer
   
   # Deploy to Cloud Run
   gcloud run deploy screenshot-optimizer \
     --image gcr.io/YOUR_PROJECT_ID/screenshot-optimizer \
     --platform managed \
     --region asia-southeast2 \
     --allow-unauthenticated \
     --memory 2Gi \
     --cpu 2
   ```

3. **Get Service URL**
   ```bash
   gcloud run services describe screenshot-optimizer --region asia-southeast2
   ```

### Custom Domain (GCP)

```bash
# Map domain
gcloud run domain-mappings create \
  --service screenshot-optimizer \
  --domain www.yourdomain.com \
  --region asia-southeast2

# Follow DNS instructions provided
```

### Cost Optimization

- Cloud Run charges per request
- Free tier: 2 million requests/month
- Optimize: Set min instances = 0 untuk auto-scale down

---

## AWS EC2

**Use Case:** Full control, persistent server

### Prerequisites
- AWS account
- EC2 instance (t2.micro free tier eligible)

### Setup Instance

1. **Launch EC2**
   - AMI: Ubuntu 22.04 LTS
   - Instance type: t2.small (minimum recommended)
   - Security group: Allow HTTP (80), HTTPS (443), SSH (22)
   - Key pair: Create/download untuk SSH access

2. **Connect via SSH**
   ```bash
   ssh -i your-key.pem ubuntu@your-ec2-ip
   ```

3. **Install Dependencies**
   ```bash
   # Update system
   sudo apt update && sudo apt upgrade -y
   
   # Install Python & pip
   sudo apt install python3 python3-pip -y
   
   # Install git
   sudo apt install git -y
   
   # Clone repository
   git clone https://github.com/username/screenshot-optimizer.git
   cd screenshot-optimizer
   
   # Install requirements
   pip3 install -r requirements.txt
   ```

4. **Setup Nginx (Reverse Proxy)**
   ```bash
   sudo apt install nginx -y
   
   # Create config
   sudo nano /etc/nginx/sites-available/streamlit
   ```
   
   Add:
   ```nginx
   server {
       listen 80;
       server_name your-domain.com;
       
       location / {
           proxy_pass http://localhost:8501;
           proxy_http_version 1.1;
           proxy_set_header Upgrade $http_upgrade;
           proxy_set_header Connection "upgrade";
           proxy_set_header Host $host;
           proxy_cache_bypass $http_upgrade;
       }
   }
   ```
   
   Enable:
   ```bash
   sudo ln -s /etc/nginx/sites-available/streamlit /etc/nginx/sites-enabled/
   sudo nginx -t
   sudo systemctl restart nginx
   ```

5. **Setup Systemd Service**
   ```bash
   sudo nano /etc/systemd/system/streamlit.service
   ```
   
   Add:
   ```ini
   [Unit]
   Description=Streamlit Screenshot Optimizer
   After=network.target
   
   [Service]
   Type=simple
   User=ubuntu
   WorkingDirectory=/home/ubuntu/screenshot-optimizer
   ExecStart=/usr/local/bin/streamlit run app.py
   Restart=always
   
   [Install]
   WantedBy=multi-user.target
   ```
   
   Enable & start:
   ```bash
   sudo systemctl daemon-reload
   sudo systemctl enable streamlit
   sudo systemctl start streamlit
   sudo systemctl status streamlit
   ```

6. **SSL Certificate (Let's Encrypt)**
   ```bash
   sudo apt install certbot python3-certbot-nginx -y
   sudo certbot --nginx -d your-domain.com
   ```

### Monitoring & Maintenance

```bash
# View logs
sudo journalctl -u streamlit -f

# Restart service
sudo systemctl restart streamlit

# Check status
sudo systemctl status streamlit

# Update app
cd /home/ubuntu/screenshot-optimizer
git pull
sudo systemctl restart streamlit
```

---

## Docker Deployment

**Use Case:** Containerized deployment, portable across platforms

### Dockerfile (Enhanced)

```dockerfile
FROM python:3.10-slim

# Set working directory
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    libgl1-mesa-glx \
    libglib2.0-0 \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy application
COPY . .

# Expose port
EXPOSE 8501

# Health check
HEALTHCHECK CMD curl --fail http://localhost:8501/_stcore/health || exit 1

# Run app
CMD ["streamlit", "run", "app.py", "--server.address=0.0.0.0"]
```

### Docker Compose (Production)

Create `docker-compose.yml`:

```yaml
version: '3.8'

services:
  app:
    build: .
    ports:
      - "8501:8501"
    environment:
      - STREAMLIT_SERVER_HEADLESS=true
      - STREAMLIT_SERVER_ENABLE_CORS=false
    volumes:
      - ./data:/app/data
    restart: unless-stopped
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8501/_stcore/health"]
      interval: 30s
      timeout: 10s
      retries: 3
    deploy:
      resources:
        limits:
          cpus: '2'
          memory: 2G
        reservations:
          cpus: '1'
          memory: 1G
```

### Build & Run

```bash
# Build image
docker build -t screenshot-optimizer .

# Run container
docker run -d -p 8501:8501 --name screenshot-app screenshot-optimizer

# Or with docker-compose
docker-compose up -d

# View logs
docker logs -f screenshot-app

# Stop
docker stop screenshot-app

# Remove
docker rm screenshot-app
```

### Docker Hub (Sharing Image)

```bash
# Login
docker login

# Tag image
docker tag screenshot-optimizer username/screenshot-optimizer:v1.0

# Push
docker push username/screenshot-optimizer:v1.0

# Pull & run (on any machine)
docker pull username/screenshot-optimizer:v1.0
docker run -d -p 8501:8501 username/screenshot-optimizer:v1.0
```

---

## Performance Optimization

### Caching Strategy

Add to `app.py`:

```python
import streamlit as st

# Cache data loading
@st.cache_data(ttl=3600)  # Cache for 1 hour
def load_trending_hashtags():
    # Your hashtag loading logic
    return hashtags

# Cache resource-intensive operations
@st.cache_resource
def load_model():
    # Load ML models once
    return model
```

### Resource Limits

For production, set appropriate limits:

```python
# config.toml additions
[server]
maxUploadSize = 10  # MB
maxMessageSize = 200  # MB

[browser]
serverAddress = "0.0.0.0"
gatherUsageStats = false
```

### CDN for Static Assets (Optional)

- Upload optimized images ke CDN (Cloudflare, AWS CloudFront)
- Serve dari CDN untuk faster load times
- Reduce server bandwidth

---

## Monitoring & Analytics

### Application Monitoring

1. **Streamlit Analytics** (Built-in)
   - Available di Streamlit Cloud dashboard
   - Shows: sessions, errors, resource usage

2. **Google Analytics** (Custom)
   
   Add to `app.py`:
   ```python
   import streamlit.components.v1 as components
   
   # Google Analytics tracking
   GA_TRACKING = """
   <!-- Global site tag (gtag.js) - Google Analytics -->
   <script async src="https://www.googletagmanager.com/gtag/js?id=GA_MEASUREMENT_ID"></script>
   <script>
     window.dataLayer = window.dataLayer || [];
     function gtag(){dataLayer.push(arguments);}
     gtag('js', new Date());
     gtag('config', 'GA_MEASUREMENT_ID');
   </script>
   """
   components.html(GA_TRACKING)
   ```

3. **Error Tracking** (Sentry)
   
   ```bash
   pip install sentry-sdk
   ```
   
   Add to `app.py`:
   ```python
   import sentry_sdk
   
   sentry_sdk.init(
       dsn="YOUR_SENTRY_DSN",
       traces_sample_rate=1.0
   )
   ```

### Server Monitoring (For EC2/VPS)

```bash
# Install monitoring tools
sudo apt install htop iotop -y

# Monitor CPU/RAM
htop

# Monitor disk I/O
iotop

# Check disk space
df -h

# Monitor network
sudo apt install nethogs -y
sudo nethogs
```

---

## Backup & Recovery

### Database Backup (If Applicable)

Currently app tidak menggunakan database, tapi untuk future:

```bash
# Backup script
#!/bin/bash
DATE=$(date +%Y%m%d_%H%M%S)
BACKUP_DIR="/backups"

# Backup application files
tar -czf $BACKUP_DIR/app_$DATE.tar.gz /path/to/app

# Backup database (if exists)
# pg_dump dbname > $BACKUP_DIR/db_$DATE.sql

# Rotate old backups (keep last 7 days)
find $BACKUP_DIR -name "*.tar.gz" -mtime +7 -delete
```

### Disaster Recovery

1. **Code**: Backed up di GitHub
2. **Configuration**: Document all settings
3. **Data**: Regular backups jika ada user data
4. **Secrets**: Store di secure vault (1Password, AWS Secrets Manager)

---

## Security Best Practices

### Environment Variables

Never commit secrets! Use environment variables:

```python
import os

API_KEY = os.getenv('API_KEY')
DB_PASSWORD = os.getenv('DB_PASSWORD')
```

Set in deployment:
```bash
# Heroku
heroku config:set API_KEY=your_key

# AWS
export API_KEY=your_key

# Docker
docker run -e API_KEY=your_key ...
```

### HTTPS/SSL

- ✅ Always use HTTPS in production
- ✅ Let's Encrypt for free certificates
- ✅ Configure HSTS headers

### Rate Limiting

Add rate limiting untuk prevent abuse:

```python
from streamlit_extras.app_logo import add_logo
import time

# Simple rate limiting
if 'last_request' not in st.session_state:
    st.session_state.last_request = 0

current_time = time.time()
if current_time - st.session_state.last_request < 2:  # 2 second cooldown
    st.warning("Please wait before making another request")
    st.stop()

st.session_state.last_request = current_time
```

### Input Validation

Always validate user input:

```python
# File size validation
if uploaded_file.size > 10 * 1024 * 1024:  # 10MB
    st.error("File too large! Max 10MB.")
    st.stop()

# File type validation
if uploaded_file.type not in ['image/png', 'image/jpeg']:
    st.error("Invalid file type! Please upload PNG or JPG.")
    st.stop()
```

---

## Troubleshooting

### Common Issues

**Issue:** App crashes on startup

**Solution:**
```bash
# Check dependencies
pip install --upgrade -r requirements.txt

# Check Python version
python --version  # Should be 3.8+

# Check logs
streamlit run app.py --logger.level=debug
```

---

**Issue:** High memory usage

**Solution:**
- Optimize image processing
- Reduce cache size
- Implement pagination
- Use lazy loading

---

**Issue:** Slow response times

**Checklist:**
- [ ] Images optimized?
- [ ] Caching enabled?
- [ ] Server resources adequate?
- [ ] Network latency?

**Solutions:**
- Add @st.cache_data decorators
- Resize images before processing
- Upgrade server resources
- Use CDN untuk static assets

---

**Issue:** SSL certificate errors

**Solution:**
```bash
# Renew Let's Encrypt certificate
sudo certbot renew

# Force renewal
sudo certbot renew --force-renewal

# Check certificate status
sudo certbot certificates
```

---

## Cost Estimation

### Streamlit Cloud
- **Free**: Public apps, community support
- **Teams**: $250/month, private apps, custom domains

### Heroku
- **Free**: Limited hours, sleeps after 30min idle
- **Hobby**: $7/month, always on
- **Standard**: $25/month, better performance

### GCP Cloud Run
- **Free tier**: 2M requests/month
- **Paid**: ~$0.00002400/request
- **Estimated**: $5-20/month untuk moderate traffic

### AWS EC2
- **t2.micro**: Free tier (1 year)
- **t2.small**: ~$17/month
- **t2.medium**: ~$34/month

---

## Conclusion

**Recommended for:**
- **MVP/Testing**: Streamlit Cloud (free, easy)
- **Small Business**: Heroku Hobby ($7/month)
- **Scaling Business**: GCP Cloud Run (auto-scale)
- **Enterprise**: AWS EC2 (full control)

**Next Steps:**
1. Choose deployment platform
2. Follow relevant guide above
3. Test thoroughly
4. Monitor performance
5. Iterate based on user feedback

---

**Need Help?**

Contact: aryhharyanto@proton.me

---

*Last updated: February 2026*
