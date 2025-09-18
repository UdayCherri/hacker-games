#!/bin/bash

# Quick deployment script for DigitalOcean
# This script handles the most common deployment scenario

set -e

echo "🚀 HackerTroupe CTF - Quick DigitalOcean Deploy"
echo "============================================="

# Check if we're in the right directory
if [ ! -f "docker-compose.prod.yml" ]; then
    echo "❌ Please run this script from the CTF-Platform directory"
    exit 1
fi

# Check if .env exists
if [ ! -f ".env" ]; then
    echo "📝 Creating environment file..."
    cp .env.production .env
    
    # Generate secure secrets
    SECRET_KEY=$(openssl rand -hex 32)
    DB_PASSWORD=$(openssl rand -base64 32 | tr -d "=+/" | cut -c1-25)
    
    # Update secrets in .env
    sed -i "s/CHANGE-THIS-TO-A-RANDOM-32-CHAR-HEX-STRING/$SECRET_KEY/" .env
    sed -i "s/CHANGE-THIS-TO-A-STRONG-PASSWORD/$DB_PASSWORD/" .env
    
    echo "✅ Secure environment file created"
fi

# Create required directories
mkdir -p logs/nginx backups nginx/ssl

# Deploy the platform
echo "🏗️ Deploying platform..."
docker-compose -f docker-compose.prod.yml up -d --build

# Wait for services
echo "⏳ Waiting for services to start..."
sleep 30

# Check status
docker-compose -f docker-compose.prod.yml ps

# Get server IP
SERVER_IP=$(curl -s http://ipecho.net/plain 2>/dev/null || echo "YOUR_SERVER_IP")

echo ""
echo "🎉 Deployment complete!"
echo "🌐 Access: http://$SERVER_IP"
echo "👤 Admin: admin / admin123"
echo ""
echo "⚠️ IMPORTANT: Change admin password immediately!"
echo ""
echo "📚 Next steps:"
echo "1. Visit http://$SERVER_IP and login"
echo "2. Change admin password"
echo "3. Run './setup-ssl.sh yourdomain.com' for HTTPS"
echo "4. Create your first challenges"