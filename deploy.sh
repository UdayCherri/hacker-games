#!/bin/bash

# HackerTroupe CTF Platform Deployment Script

set -e

echo "🚀 Starting HackerTroupe CTF Platform deployment..."

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    echo "❌ Docker is not installed. Please install Docker first."
    exit 1
fi

# Check if Docker Compose is installed
if ! command -v docker-compose &> /dev/null; then
    echo "❌ Docker Compose is not installed. Please install Docker Compose first."
    exit 1
fi

# Create environment file if it doesn't exist
if [ ! -f .env ]; then
    echo "📝 Creating environment file..."
    cp .env.example .env
    
    # Generate a random secret key
    SECRET_KEY=$(openssl rand -hex 32)
    sed -i "s/your-super-secret-key-change-this-in-production/$SECRET_KEY/" .env
    
    echo "✅ Environment file created. Please review .env file before continuing."
    echo "⚠️  Make sure to change default passwords and settings!"
fi

# Create uploads directory
mkdir -p app/static/uploads

# Pull latest images
echo "📦 Pulling Docker images..."
docker-compose pull

# Build and start services
echo "🏗️  Building and starting services..."
docker-compose up -d

# Wait for database to be ready
echo "⏳ Waiting for database to be ready..."
sleep 10

# Check if services are running
echo "🔍 Checking service status..."
docker-compose ps

# Display access information
echo ""
echo "🎉 HackerTroupe CTF Platform deployed successfully!"
echo ""
echo "📍 Access Information:"
echo "   Web Interface: http://localhost"
echo "   Admin Login: admin / admin123"
echo ""
echo "⚠️  IMPORTANT SECURITY STEPS:"
echo "   1. Change the admin password immediately"
echo "   2. Review the .env file settings"
echo "   3. Set up SSL certificates for production"
echo ""
echo "📊 View logs: docker-compose logs -f"
echo "🛑 Stop platform: docker-compose down"
echo ""

# Check if platform is accessible
echo "🔍 Testing platform accessibility..."
sleep 5
if curl -f http://localhost > /dev/null 2>&1; then
    echo "✅ Platform is accessible at http://localhost"
else
    echo "❌ Platform may not be ready yet. Check logs with: docker-compose logs"
fi