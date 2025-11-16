# IRMS Deployment Guide

## Production Deployment Checklist

### Pre-Deployment

- [ ] Generate strong SECRET_KEY
- [ ] Set DEBUG=False
- [ ] Configure ALLOWED_HOSTS
- [ ] Set up PostgreSQL database
- [ ] Configure Redis for Celery
- [ ] Set up email service (SMTP/SendGrid/etc.)
- [ ] Configure backup strategy
- [ ] Set up monitoring and logging
- [ ] Review security settings
- [ ] Configure HTTPS/SSL certificates

### Environment Configuration

Create a `.env` file with production settings:

```env
# Security
SECRET_KEY=your-very-long-and-random-secret-key-here
DEBUG=False
ALLOWED_HOSTS=yourdomain.com,www.yourdomain.com

# Database
DB_NAME=irms_production
DB_USER=irms_prod_user
DB_PASSWORD=strong-password-here
DB_HOST=your-db-host.com
DB_PORT=5432

# Redis
CELERY_BROKER_URL=redis://your-redis-host:6379/0

# Email
EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend
EMAIL_HOST=smtp.sendgrid.net
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_HOST_USER=apikey
EMAIL_HOST_PASSWORD=your-sendgrid-api-key
DEFAULT_FROM_EMAIL=irms@yourdomain.com

# CORS
CORS_ALLOWED_ORIGINS=https://yourdomain.com,https://api.yourdomain.com
```

## Docker Deployment

### Using Docker Compose

1. **Build and start services**
```bash
docker-compose up -d --build
```

2. **Run migrations**
```bash
docker-compose exec web python manage.py migrate
```

3. **Create superuser**
```bash
docker-compose exec web python manage.py createsuperuser
```

4. **Collect static files**
```bash
docker-compose exec web python manage.py collectstatic --noinput
```

### Production docker-compose.yml

```yaml
version: '3.8'

services:
  nginx:
    image: nginx:alpine
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf
      - static_volume:/app/staticfiles
      - media_volume:/app/media
      - ./ssl:/etc/nginx/ssl
    depends_on:
      - web

  db:
    image: postgres:15
    environment:
      POSTGRES_DB: ${DB_NAME}
      POSTGRES_USER: ${DB_USER}
      POSTGRES_PASSWORD: ${DB_PASSWORD}
    volumes:
      - postgres_data:/var/lib/postgresql/data
    restart: unless-stopped

  redis:
    image: redis:7-alpine
    restart: unless-stopped

  web:
    build: .
    command: gunicorn irms.wsgi:application --bind 0.0.0.0:8000 --workers 4 --timeout 120
    volumes:
      - static_volume:/app/staticfiles
      - media_volume:/app/media
    env_file:
      - .env
    depends_on:
      - db
      - redis
    restart: unless-stopped

  celery:
    build: .
    command: celery -A irms worker -l info --concurrency=4
    env_file:
      - .env
    depends_on:
      - db
      - redis
    restart: unless-stopped

  celery-beat:
    build: .
    command: celery -A irms beat -l info
    env_file:
      - .env
    depends_on:
      - db
      - redis
    restart: unless-stopped

volumes:
  postgres_data:
  static_volume:
  media_volume:
```

## Traditional Server Deployment

### Ubuntu/Debian Server Setup

1. **Update system**
```bash
sudo apt update && sudo apt upgrade -y
```

2. **Install dependencies**
```bash
sudo apt install -y python3-pip python3-venv postgresql postgresql-contrib redis-server nginx
```

3. **Create application user**
```bash
sudo adduser --system --group --home /opt/irms irms
```

4. **Clone and setup application**
```bash
sudo -u irms git clone <repo-url> /opt/irms/app
cd /opt/irms/app
sudo -u irms python3 -m venv venv
sudo -u irms venv/bin/pip install -r requirements.txt
```

5. **Configure PostgreSQL**
```bash
sudo -u postgres createuser irms
sudo -u postgres createdb irms_db -O irms
sudo -u postgres psql -c "ALTER USER irms WITH PASSWORD 'your-password';"
```

6. **Setup systemd services**

Create `/etc/systemd/system/irms.service`:
```ini
[Unit]
Description=IRMS Gunicorn Service
After=network.target

[Service]
User=irms
Group=irms
WorkingDirectory=/opt/irms/app
Environment="PATH=/opt/irms/app/venv/bin"
ExecStart=/opt/irms/app/venv/bin/gunicorn \
          --workers 4 \
          --bind unix:/opt/irms/app/irms.sock \
          irms.wsgi:application

[Install]
WantedBy=multi-user.target
```

Create `/etc/systemd/system/irms-celery.service`:
```ini
[Unit]
Description=IRMS Celery Service
After=network.target

[Service]
User=irms
Group=irms
WorkingDirectory=/opt/irms/app
Environment="PATH=/opt/irms/app/venv/bin"
ExecStart=/opt/irms/app/venv/bin/celery -A irms worker -l info

[Install]
WantedBy=multi-user.target
```

7. **Enable and start services**
```bash
sudo systemctl enable irms irms-celery
sudo systemctl start irms irms-celery
```

8. **Configure Nginx**

Create `/etc/nginx/sites-available/irms`:
```nginx
server {
    listen 80;
    server_name yourdomain.com;

    client_max_body_size 100M;

    location /static/ {
        alias /opt/irms/app/staticfiles/;
    }

    location /media/ {
        alias /opt/irms/app/media/;
    }

    location / {
        proxy_pass http://unix:/opt/irms/app/irms.sock;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

Enable site:
```bash
sudo ln -s /etc/nginx/sites-available/irms /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

## SSL/HTTPS Setup

### Using Let's Encrypt (Certbot)

```bash
sudo apt install certbot python3-certbot-nginx
sudo certbot --nginx -d yourdomain.com
```

## Backup Strategy

### Database Backups

Create backup script `/opt/irms/backup.sh`:
```bash
#!/bin/bash
BACKUP_DIR="/opt/irms/backups"
DATE=$(date +%Y%m%d_%H%M%S)
mkdir -p $BACKUP_DIR

# Database backup
pg_dump -U irms irms_db | gzip > $BACKUP_DIR/db_$DATE.sql.gz

# Media files backup
tar -czf $BACKUP_DIR/media_$DATE.tar.gz /opt/irms/app/media/

# Keep only last 30 days
find $BACKUP_DIR -name "*.gz" -mtime +30 -delete
```

Add to crontab:
```bash
0 2 * * * /opt/irms/backup.sh
```

## Monitoring

### Application Monitoring

Install Sentry for error tracking:
```bash
pip install sentry-sdk
```

Add to settings.py:
```python
import sentry_sdk
from sentry_sdk.integrations.django import DjangoIntegration

sentry_sdk.init(
    dsn="YOUR_SENTRY_DSN",
    integrations=[DjangoIntegration()],
    traces_sample_rate=1.0,
)
```

### Server Monitoring

Use tools like:
- Prometheus + Grafana
- Datadog
- New Relic

## Security Hardening

### 1. Firewall Configuration
```bash
sudo ufw allow 22/tcp
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp
sudo ufw enable
```

### 2. Fail2ban
```bash
sudo apt install fail2ban
sudo systemctl enable fail2ban
```

### 3. Database Security
- Use strong passwords
- Restrict database access to localhost
- Enable SSL connections

### 4. Application Security
- Keep dependencies updated
- Use environment variables for secrets
- Enable CSRF protection
- Configure secure cookies
- Implement rate limiting

## Performance Optimization

### 1. Database Optimization
```sql
-- Create indexes
CREATE INDEX idx_incident_created_at ON incidents_incident(created_at DESC);
CREATE INDEX idx_incident_severity ON incidents_incident(severity);
```

### 2. Caching
Add Redis caching in settings.py:
```python
CACHES = {
    'default': {
        'BACKEND': 'django_redis.cache.RedisCache',
        'LOCATION': 'redis://127.0.0.1:6379/1',
    }
}
```

### 3. Static File Optimization
- Use CDN for static files
- Enable gzip compression
- Optimize images

## Scaling

### Horizontal Scaling
- Load balancer (HAProxy/AWS ELB)
- Multiple application servers
- Database replication
- Redis cluster

### Vertical Scaling
- Increase server resources
- Optimize queries
- Add database indexes
- Implement caching

## Maintenance

### Regular Tasks
- Update dependencies monthly
- Review logs weekly
- Database vacuuming
- Clear old evidence files
- Review user access

### Update Procedure
```bash
cd /opt/irms/app
sudo -u irms git pull
sudo -u irms venv/bin/pip install -r requirements.txt
sudo -u irms venv/bin/python manage.py migrate
sudo -u irms venv/bin/python manage.py collectstatic --noinput
sudo systemctl restart irms irms-celery
```

## Troubleshooting

### Check Service Status
```bash
sudo systemctl status irms
sudo systemctl status irms-celery
sudo journalctl -u irms -f
```

### Database Issues
```bash
# Check connections
sudo -u postgres psql -c "SELECT * FROM pg_stat_activity;"

# Reset connection
sudo systemctl restart postgresql
```

### Performance Issues
```bash
# Check server resources
htop
df -h
free -m

# Check Django logs
tail -f /opt/irms/app/logs/irms.log
```
