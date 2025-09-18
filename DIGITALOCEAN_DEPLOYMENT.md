# DigitalOcean Deployment Guide for HackerTroupe CTF Platform

This guide will walk you through deploying your CTF platform to DigitalOcean using a Docker Droplet.

## Prerequisites

1. **DigitalOcean Account** - Sign up at [digitalocean.com](https://digitalocean.com)
2. **SSH Key** - For secure server access
3. **Domain Name** (optional) - For custom domain setup

## Deployment Options

### Option 1: One-Click Docker Droplet (Recommended)

This is the easiest way to get started quickly.

#### Step 1: Create Docker Droplet

1. **Login to DigitalOcean**
2. **Create → Droplets**
3. **Choose Image**: Marketplace → Docker on Ubuntu
4. **Choose Plan**:
   - **Basic**: $12/month (2GB RAM, 1 vCPU) - Good for small teams
   - **Regular**: $24/month (4GB RAM, 2 vCPUs) - Recommended for active CTFs
5. **Choose Region**: Select closest to your participants
6. **Authentication**: Add your SSH key
7. **Hostname**: `hackertroupe-ctf`
8. **Create Droplet**

#### Step 2: Connect to Your Server

```bash
ssh root@YOUR_DROPLET_IP
```

#### Step 3: Deploy the CTF Platform

```bash
# Update system
apt update && apt upgrade -y

# Install git
apt install git -y

# Clone your CTF platform
git clone https://github.com/YOUR_USERNAME/CTF-Platform.git
cd CTF-Platform

# Set up environment variables for production
cp .env.example .env
nano .env
```

Edit the `.env` file with production settings:

```env
# IMPORTANT: Change these for production!
SECRET_KEY=your-super-secure-random-key-here
DATABASE_URL=postgresql://ctf_user:STRONG_PASSWORD_HERE@db:5432/ctf_db
REDIS_URL=redis://redis:6379/0

# CTF Settings
CTF_NAME=HackerTroupe CTF
WRONG_FLAG_PENALTY=5
MIN_CHALLENGE_POINTS=50
POINTS_DECAY_RATE=5
```

#### Step 4: Configure for Production

Create a production Docker Compose file:

```bash
cp docker-compose.yml docker-compose.prod.yml
nano docker-compose.prod.yml
```

#### Step 5: Deploy

```bash
# Start the platform
docker-compose -f docker-compose.prod.yml up -d

# Check if everything is running
docker-compose ps

# View logs if needed
docker-compose logs -f web
```

Your CTF platform will be available at `http://YOUR_DROPLET_IP`

### Option 2: Custom Droplet Setup

If you prefer more control over the setup:

#### Step 1: Create Ubuntu Droplet

1. **Choose Image**: Ubuntu 22.04 LTS
2. **Size**: Same recommendations as above
3. **Add SSH key**
4. **Create Droplet**

#### Step 2: Install Dependencies

```bash
ssh root@YOUR_DROPLET_IP

# Update system
apt update && apt upgrade -y

# Install Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sh get-docker.sh

# Install Docker Compose
curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
chmod +x /usr/local/bin/docker-compose

# Install other tools
apt install git nginx certbot python3-certbot-nginx -y
```

#### Step 3: Deploy Application

Follow the same steps as Option 1 from Step 3 onwards.

## SSL/HTTPS Setup

### Using Cloudflare (Recommended - Free)

1. **Add your domain to Cloudflare**
2. **Update nameservers** to Cloudflare's
3. **Create A record**: `@` → `YOUR_DROPLET_IP`
4. **Create A record**: `www` → `YOUR_DROPLET_IP`
5. **Enable SSL/TLS**: Full (strict)
6. **Update nginx config** to use your domain

### Using Let's Encrypt (Free)

```bash
# Install certbot
apt install certbot python3-certbot-nginx -y

# Get SSL certificate
certbot --nginx -d yourdomain.com -d www.yourdomain.com

# Auto-renewal (optional)
crontab -e
# Add: 0 12 * * * /usr/bin/certbot renew --quiet
```

## Domain Configuration

### Update Nginx Configuration

```bash
nano nginx/nginx.conf
```

Replace `localhost` with your domain name:

```nginx
server_name yourdomain.com www.yourdomain.com;
```

### Restart Services

```bash
docker-compose restart nginx
```

## Security Hardening

### 1. Firewall Setup

```bash
# Install and configure UFW
ufw allow ssh
ufw allow 80
ufw allow 443
ufw --force enable
```

### 2. SSH Hardening

```bash
nano /etc/ssh/sshd_config
```

Update these settings:

```
PermitRootLogin no
PasswordAuthentication no
PubkeyAuthentication yes
```

```bash
systemctl restart ssh
```

### 3. Create Non-Root User

```bash
adduser ctf-admin
usermod -aG sudo ctf-admin
usermod -aG docker ctf-admin

# Copy SSH keys
rsync --archive --chown=ctf-admin:ctf-admin ~/.ssh /home/ctf-admin
```

### 4. Update Environment Variables

Generate strong passwords and keys:

```bash
# Generate secret key
openssl rand -hex 32

# Generate strong database password
openssl rand -base64 32
```

Update your `.env` file with these values.

## Monitoring and Maintenance

### 1. Log Management

```bash
# View application logs
docker-compose logs -f

# View specific service logs
docker-compose logs -f web
docker-compose logs -f db
```

### 2. Database Backup

Create backup script:

```bash
nano backup.sh
```

```bash
#!/bin/bash
BACKUP_DIR="/root/backups"
DATE=$(date +%Y%m%d_%H%M%S)

mkdir -p $BACKUP_DIR

# Backup database
docker exec ctf_db pg_dump -U ctf_user ctf_db > $BACKUP_DIR/ctf_backup_$DATE.sql

# Backup uploaded files
tar -czf $BACKUP_DIR/uploads_backup_$DATE.tar.gz app/static/uploads/

# Keep only last 7 days of backups
find $BACKUP_DIR -name "*.sql" -mtime +7 -delete
find $BACKUP_DIR -name "*.tar.gz" -mtime +7 -delete

echo "Backup completed: $DATE"
```

```bash
chmod +x backup.sh

# Add to crontab for daily backups
crontab -e
# Add: 0 2 * * * /root/backup.sh
```

### 3. System Updates

```bash
# Update system packages
apt update && apt upgrade -y

# Update Docker images
docker-compose pull
docker-compose up -d
```

## Scaling and Performance

### 1. Increase Server Resources

If you need more performance:

1. **Resize Droplet**: DigitalOcean → Droplets → Resize
2. **Add Load Balancer**: For multiple servers
3. **Add Managed Database**: For better database performance

### 2. Redis Configuration

For better performance, consider using DigitalOcean Managed Redis:

1. **Create Managed Redis cluster**
2. **Update REDIS_URL** in `.env`
3. **Remove Redis from docker-compose.yml**

### 3. Database Optimization

For large CTFs, consider DigitalOcean Managed Databases:

1. **Create PostgreSQL cluster**
2. **Update DATABASE_URL** in `.env`
3. **Remove db service** from docker-compose.yml

## Troubleshooting

### Common Issues

1. **Container won't start**

```bash
docker-compose logs web
```

2. **Database connection issues**

```bash
docker-compose logs db
```

3. **Out of disk space**

```bash
df -h
docker system prune -a
```

4. **Memory issues**

```bash
free -m
htop
```

### Performance Monitoring

```bash
# Check resource usage
htop
docker stats

# Check disk usage
df -h
du -sh /var/lib/docker/
```

## Cost Estimation

### Monthly Costs (USD)

- **Basic Setup**: $12-24/month (Droplet only)
- **With Managed Database**: +$15/month
- **With Managed Redis**: +$15/month
- **With Load Balancer**: +$12/month
- **Domain**: $10-15/year

### Recommendations by Team Size

- **5-20 participants**: Basic $12 droplet
- **20-50 participants**: Regular $24 droplet
- **50+ participants**: $48 droplet + managed services

## Support and Maintenance

### Regular Tasks

1. **Weekly**: Check logs and system resources
2. **Monthly**: Update system packages and Docker images
3. **Before CTF**: Test all functionality and performance
4. **After CTF**: Download logs and backup data

### Getting Help

1. **DigitalOcean Community**: [community.digitalocean.com](https://community.digitalocean.com)
2. **Documentation**: [docs.digitalocean.com](https://docs.digitalocean.com)
3. **Support**: Available 24/7 with paid plans

---

**Next Steps:**

1. Create your DigitalOcean account
2. Follow Option 1 for quick deployment
3. Configure your domain and SSL
4. Test thoroughly before your CTF event

Your HackerTroupe CTF platform will be live and ready for participants!
