# 🚀 DigitalOcean Deployment Summary

## Quick Start (5 Minutes)

### 1. Create DigitalOcean Droplet

- **Image**: Docker on Ubuntu (Marketplace)
- **Size**: $12/month (2GB RAM) or $24/month (4GB RAM - recommended)
- **Region**: Choose closest to your participants
- **SSH Key**: Add your public key

### 2. Connect and Deploy

```bash
# SSH to your server
ssh root@YOUR_DROPLET_IP

# Clone repository (replace with your repo URL)
git clone https://github.com/YOUR_USERNAME/CTF-Platform.git
cd CTF-Platform

# Quick deploy
chmod +x *.sh
./quick-deploy.sh
```

### 3. Access Your Platform

- **URL**: `http://YOUR_DROPLET_IP`
- **Admin**: `admin` / `admin123`
- **⚠️ CHANGE PASSWORD IMMEDIATELY!**

## Full Production Setup

### 1. Complete Deployment

```bash
# Full deployment with all features
./deploy-digitalocean.sh
```

### 2. Domain Setup (Optional but Recommended)

```bash
# After pointing your domain to the server IP
./setup-ssl.sh yourdomain.com
```

## What Gets Deployed

### Services

- **Flask App**: Your CTF platform
- **PostgreSQL**: Database for users/challenges
- **Redis**: Caching for performance
- **Nginx**: Reverse proxy with security
- **Watchtower**: Automatic updates (optional)

### Security Features

- ✅ Firewall (UFW) configured
- ✅ Rate limiting on login/API
- ✅ Security headers enabled
- ✅ HTTPS ready (with domain)
- ✅ Strong passwords generated
- ✅ CSRF protection enabled

### Monitoring & Backups

- ✅ Daily database backups at 2 AM
- ✅ Log management configured
- ✅ Health check endpoint
- ✅ Container restart policies

## Cost Breakdown

### Monthly Costs

| Component | Basic   | Recommended | Enterprise |
| --------- | ------- | ----------- | ---------- |
| Droplet   | $12     | $24         | $48        |
| Domain    | $1      | $1          | $1         |
| **Total** | **$13** | **$25**     | **$49**    |

### Recommended Configurations

- **5-20 users**: Basic ($12 droplet)
- **20-50 users**: Recommended ($24 droplet)
- **50+ users**: Enterprise ($48 droplet + managed services)

## Management Commands

### View Status

```bash
cd CTF-Platform
docker-compose -f docker-compose.prod.yml ps
```

### View Logs

```bash
# All services
docker-compose -f docker-compose.prod.yml logs -f

# Specific service
docker-compose -f docker-compose.prod.yml logs -f web
```

### Restart Services

```bash
# Restart all
docker-compose -f docker-compose.prod.yml restart

# Restart specific service
docker-compose -f docker-compose.prod.yml restart web
```

### Manual Backup

```bash
/root/backup-ctf.sh
```

### Update Platform

```bash
git pull
docker-compose -f docker-compose.prod.yml up -d --build
```

## Troubleshooting

### Platform Not Loading

```bash
# Check container status
docker-compose -f docker-compose.prod.yml ps

# Check application logs
docker-compose -f docker-compose.prod.yml logs web

# Check if port 80 is accessible
curl http://localhost/health
```

### Database Issues

```bash
# Check database logs
docker-compose -f docker-compose.prod.yml logs db

# Connect to database
docker exec -it ctf_db_prod psql -U ctf_user ctf_db
```

### SSL Issues

```bash
# Check nginx logs
docker-compose -f docker-compose.prod.yml logs nginx

# Test SSL certificate
curl -I https://yourdomain.com
```

### Out of Space

```bash
# Check disk usage
df -h

# Clean up Docker
docker system prune -a
```

## Performance Optimization

### For High Traffic

1. **Upgrade Droplet**: More CPU/RAM
2. **Use Managed Database**: Better performance
3. **Add Load Balancer**: Multiple app instances
4. **Use CDN**: Faster static file delivery

### Monitoring Commands

```bash
# Resource usage
htop
docker stats

# Database performance
docker exec -it ctf_db_prod psql -U ctf_user ctf_db -c "SELECT * FROM pg_stat_activity;"
```

## Security Checklist

### Before Going Live

- [ ] Changed admin password
- [ ] Updated .env with strong secrets
- [ ] Configured firewall (UFW)
- [ ] Set up HTTPS with domain
- [ ] Tested all functionality
- [ ] Configured backups
- [ ] Reviewed logs

### Regular Maintenance

- [ ] Weekly: Check logs and resources
- [ ] Monthly: Update system packages
- [ ] Before CTF: Performance test
- [ ] After CTF: Backup and analyze

## Support

### DigitalOcean Resources

- **Tutorials**: [digitalocean.com/community/tutorials](https://digitalocean.com/community/tutorials)
- **Support**: Available 24/7 with paid plans
- **Monitoring**: Built-in monitoring dashboard

### Platform Support

- **Logs**: Check Docker logs for issues
- **Database**: PostgreSQL logs and queries
- **Performance**: Use `htop` and `docker stats`

---

## 🎯 Success Checklist

After deployment, verify:

- [ ] ✅ Platform loads at `http://YOUR_IP`
- [ ] ✅ Admin login works
- [ ] ✅ Can create challenges
- [ ] ✅ User registration works
- [ ] ✅ Flag submission works
- [ ] ✅ Leaderboard updates
- [ ] ✅ File uploads work
- [ ] ✅ HTTPS configured (if using domain)

Your HackerTroupe CTF platform is now live on DigitalOcean! 🏆
