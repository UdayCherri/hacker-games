#!/bin/bash

# DigitalOcean Deployment Script for HackerTroupe CTF Platform
# Run this script on your DigitalOcean droplet after cloning the repository

set -e

echo "🚀 HackerTroupe CTF Platform - DigitalOcean Deployment"
echo "=================================================="

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Check if running as root
if [ "$EUID" -ne 0 ]; then
    echo -e "${RED}❌ Please run this script as root (use sudo)${NC}"
    exit 1
fi

echo -e "${BLUE}📋 Pre-deployment checklist:${NC}"
echo "1. ✅ DigitalOcean droplet created"
echo "2. ✅ SSH access configured"
echo "3. ✅ Repository cloned"
echo "4. ⏳ System dependencies"
echo "5. ⏳ Environment configuration"
echo "6. ⏳ SSL certificate (optional)"
echo "7. ⏳ Firewall setup"
echo ""

# Update system
echo -e "${YELLOW}📦 Updating system packages...${NC}"
apt update && apt upgrade -y

# Install required packages
echo -e "${YELLOW}📦 Installing required packages...${NC}"
apt install -y curl git ufw htop nano wget unzip

# Install Docker if not present
if ! command -v docker &> /dev/null; then
    echo -e "${YELLOW}🐳 Installing Docker...${NC}"
    curl -fsSL https://get.docker.com -o get-docker.sh
    sh get-docker.sh
    rm get-docker.sh
else
    echo -e "${GREEN}✅ Docker already installed${NC}"
fi

# Install Docker Compose if not present
if ! command -v docker-compose &> /dev/null; then
    echo -e "${YELLOW}🐳 Installing Docker Compose...${NC}"
    curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
    chmod +x /usr/local/bin/docker-compose
else
    echo -e "${GREEN}✅ Docker Compose already installed${NC}"
fi

# Create necessary directories
echo -e "${YELLOW}📁 Creating directories...${NC}"
mkdir -p logs/nginx backups

# Setup environment file
echo -e "${YELLOW}⚙️ Setting up environment configuration...${NC}"
if [ ! -f .env ]; then
    cp .env.example .env
    
    # Generate secure secrets
    SECRET_KEY=$(openssl rand -hex 32)
    DB_PASSWORD=$(openssl rand -base64 32 | tr -d "=+/" | cut -c1-25)
    
    # Update .env file
    sed -i "s/your-super-secret-key-change-this-in-production/$SECRET_KEY/" .env
    sed -i "s/ctf_password/$DB_PASSWORD/" .env
    
    # Add to docker-compose environment
    echo "DB_PASSWORD=$DB_PASSWORD" >> .env
    
    echo -e "${GREEN}✅ Environment file created with secure secrets${NC}"
else
    echo -e "${BLUE}ℹ️ Environment file already exists${NC}"
fi

# Setup firewall
echo -e "${YELLOW}🔥 Configuring firewall...${NC}"
ufw --force reset
ufw allow ssh
ufw allow 80/tcp
ufw allow 443/tcp
ufw --force enable
echo -e "${GREEN}✅ Firewall configured${NC}"

# Pull Docker images
echo -e "${YELLOW}📥 Pulling Docker images...${NC}"
docker-compose -f docker-compose.prod.yml pull

# Build and start services
echo -e "${YELLOW}🏗️ Building and starting services...${NC}"
docker-compose -f docker-compose.prod.yml up -d --build

# Wait for services to start
echo -e "${YELLOW}⏳ Waiting for services to start...${NC}"
sleep 30

# Check service status
echo -e "${YELLOW}🔍 Checking service status...${NC}"
docker-compose -f docker-compose.prod.yml ps

# Test if application is responding
echo -e "${YELLOW}🧪 Testing application...${NC}"
if curl -f http://localhost/health > /dev/null 2>&1; then
    echo -e "${GREEN}✅ Application is responding${NC}"
else
    echo -e "${RED}❌ Application may not be ready yet${NC}"
    echo -e "${YELLOW}💡 Check logs with: docker-compose -f docker-compose.prod.yml logs${NC}"
fi

# Get server IP
SERVER_IP=$(curl -s http://ipecho.net/plain || curl -s http://icanhazip.com)

# Setup backup script
echo -e "${YELLOW}💾 Setting up backup script...${NC}"
cat > /root/backup-ctf.sh << 'EOF'
#!/bin/bash
BACKUP_DIR="/root/backups"
DATE=$(date +%Y%m%d_%H%M%S)

mkdir -p $BACKUP_DIR

# Backup database
docker exec ctf_db_prod pg_dump -U ctf_user ctf_db > $BACKUP_DIR/ctf_backup_$DATE.sql

# Backup uploaded files
tar -czf $BACKUP_DIR/uploads_backup_$DATE.tar.gz app/static/uploads/

# Keep only last 7 days of backups
find $BACKUP_DIR -name "*.sql" -mtime +7 -delete
find $BACKUP_DIR -name "*.tar.gz" -mtime +7 -delete

echo "Backup completed: $DATE"
EOF

chmod +x /root/backup-ctf.sh

# Add to crontab for daily backups at 2 AM
(crontab -l 2>/dev/null; echo "0 2 * * * /root/backup-ctf.sh") | crontab -

echo ""
echo -e "${GREEN}🎉 Deployment completed successfully!${NC}"
echo ""
echo -e "${BLUE}📍 Access Information:${NC}"
echo -e "   🌐 Web Interface: http://$SERVER_IP"
echo -e "   👤 Admin Login: admin / admin123"
echo ""
echo -e "${RED}⚠️ CRITICAL SECURITY STEPS:${NC}"
echo -e "   1. 🔐 Change admin password immediately"
echo -e "   2. 📝 Review .env file settings"
echo -e "   3. 🔒 Set up SSL/HTTPS for production"
echo -e "   4. 🌍 Configure your domain name"
echo ""
echo -e "${BLUE}📊 Useful Commands:${NC}"
echo -e "   📋 View logs: docker-compose -f docker-compose.prod.yml logs -f"
echo -e "   🛑 Stop platform: docker-compose -f docker-compose.prod.yml down"
echo -e "   🔄 Restart platform: docker-compose -f docker-compose.prod.yml restart"
echo -e "   💾 Manual backup: /root/backup-ctf.sh"
echo ""
echo -e "${YELLOW}📚 Next Steps:${NC}"
echo "   1. Test the platform at http://$SERVER_IP"
echo "   2. Login as admin and change password"
echo "   3. Create challenge categories"
echo "   4. Add your first challenges"
echo "   5. Configure domain and SSL (see DIGITALOCEAN_DEPLOYMENT.md)"
echo ""
echo -e "${GREEN}✅ Your HackerTroupe CTF platform is ready!${NC}"