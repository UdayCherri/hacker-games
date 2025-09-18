#!/bin/bash

# SSL Setup Script for DigitalOcean CTF Platform
# Run this after your domain is pointing to your server

set -e

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

echo -e "${BLUE}🔒 SSL Certificate Setup for HackerTroupe CTF${NC}"
echo "=============================================="

# Check if domain is provided
if [ -z "$1" ]; then
    echo -e "${RED}❌ Usage: ./setup-ssl.sh yourdomain.com${NC}"
    echo -e "${YELLOW}💡 Example: ./setup-ssl.sh hackertroupe.com${NC}"
    exit 1
fi

DOMAIN=$1
EMAIL="admin@$DOMAIN"

echo -e "${YELLOW}🌍 Setting up SSL for domain: $DOMAIN${NC}"

# Install certbot if not present
if ! command -v certbot &> /dev/null; then
    echo -e "${YELLOW}📦 Installing Certbot...${NC}"
    apt update
    apt install -y certbot python3-certbot-nginx
fi

# Stop nginx container temporarily
echo -e "${YELLOW}⏸️ Stopping nginx temporarily...${NC}"
docker-compose -f docker-compose.prod.yml stop nginx

# Get SSL certificate
echo -e "${YELLOW}🔐 Obtaining SSL certificate...${NC}"
certbot certonly \
    --standalone \
    --email $EMAIL \
    --agree-tos \
    --no-eff-email \
    -d $DOMAIN \
    -d www.$DOMAIN

# Copy certificates to nginx directory
echo -e "${YELLOW}📋 Copying certificates...${NC}"
mkdir -p nginx/ssl
cp /etc/letsencrypt/live/$DOMAIN/fullchain.pem nginx/ssl/cert.pem
cp /etc/letsencrypt/live/$DOMAIN/privkey.pem nginx/ssl/key.pem
chmod 644 nginx/ssl/cert.pem
chmod 600 nginx/ssl/key.pem

# Update nginx configuration for HTTPS
echo -e "${YELLOW}⚙️ Updating nginx configuration...${NC}"
sed -i "s/localhost/$DOMAIN www.$DOMAIN/g" nginx/nginx.prod.conf

# Uncomment HTTPS configuration
sed -i 's/# listen 443 ssl http2;/listen 443 ssl http2;/' nginx/nginx.prod.conf
sed -i 's/# ssl_certificate/ssl_certificate/' nginx/nginx.prod.conf
sed -i 's/# ssl_certificate_key/ssl_certificate_key/' nginx/nginx.prod.conf
sed -i 's/# add_header Strict-Transport-Security/add_header Strict-Transport-Security/' nginx/nginx.prod.conf

# Enable HTTP to HTTPS redirect
sed -i '/# Redirect HTTP to HTTPS/,/# }/s/# //' nginx/nginx.prod.conf

# Start nginx container
echo -e "${YELLOW}🔄 Starting nginx with SSL...${NC}"
docker-compose -f docker-compose.prod.yml up -d nginx

# Setup auto-renewal
echo -e "${YELLOW}🔄 Setting up automatic renewal...${NC}"
cat > /root/renew-ssl.sh << EOF
#!/bin/bash
certbot renew --quiet --deploy-hook "docker-compose -f /root/CTF-Platform/docker-compose.prod.yml restart nginx"
EOF

chmod +x /root/renew-ssl.sh

# Add to crontab
(crontab -l 2>/dev/null; echo "0 3 * * * /root/renew-ssl.sh") | crontab -

# Test SSL certificate
echo -e "${YELLOW}🧪 Testing SSL certificate...${NC}"
sleep 5

if curl -f https://$DOMAIN/health > /dev/null 2>&1; then
    echo -e "${GREEN}✅ SSL certificate installed successfully!${NC}"
    echo ""
    echo -e "${BLUE}🎉 Your CTF platform is now secured with HTTPS!${NC}"
    echo -e "${GREEN}🌐 Access: https://$DOMAIN${NC}"
    echo -e "${GREEN}🔒 Auto-renewal: Configured${NC}"
else
    echo -e "${RED}❌ SSL setup may have issues${NC}"
    echo -e "${YELLOW}💡 Check nginx logs: docker-compose -f docker-compose.prod.yml logs nginx${NC}"
fi

echo ""
echo -e "${YELLOW}📝 SSL Certificate Information:${NC}"
echo -e "   Domain: $DOMAIN"
echo -e "   Certificate: /etc/letsencrypt/live/$DOMAIN/fullchain.pem"
echo -e "   Private Key: /etc/letsencrypt/live/$DOMAIN/privkey.pem"
echo -e "   Auto-renewal: Every day at 3 AM"