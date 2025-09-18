# Railway Quick Deploy Script
# This script helps deploy the CTF platform to Railway.app

# Install Railway CLI
echo "Installing Railway CLI..."
npm install -g @railway/cli

# Login to Railway (this will open browser)
echo "Please login to Railway..."
railway login

# Create new Railway project
echo "Creating new Railway project..."
railway new --name hackertrouoe-ctf

# Link project
railway link

# Add PostgreSQL service
echo "Adding PostgreSQL database..."
railway add postgresql

# Set environment variables
echo "Setting environment variables..."
railway variables set FLASK_APP=run.py
railway variables set FLASK_ENV=production
railway variables set SECRET_KEY=$(openssl rand -hex 32)
railway variables set CTF_NAME="HackerTroupe CTF"
railway variables set CTF_DESCRIPTION="Mini CTF Competition Platform"
railway variables set ADMIN_EMAIL="admin@hackertrouoe.com"
railway variables set FLAG_FORMAT="THT{}"

# Deploy
echo "Deploying to Railway..."
railway up --detach

echo "Deployment initiated! Check Railway dashboard for progress."
echo "Your CTF platform will be available at: https://hackertrouoe-ctf.up.railway.app"