@echo off
REM Railway Quick Deploy Script for Windows
REM This script helps deploy the CTF platform to Railway.app

echo Installing Railway CLI...
npm install -g @railway/cli

echo Please login to Railway...
railway login

echo Creating new Railway project...
railway new --name hackertrouoe-ctf

echo Linking project...
railway link

echo Adding PostgreSQL database...
railway add postgresql

echo Setting environment variables...
railway variables set FLASK_APP=run.py
railway variables set FLASK_ENV=production
railway variables set SECRET_KEY=%RANDOM%%RANDOM%%RANDOM%
railway variables set CTF_NAME="HackerTroupe CTF"
railway variables set CTF_DESCRIPTION="Mini CTF Competition Platform"
railway variables set ADMIN_EMAIL="admin@hackertrouoe.com"
railway variables set FLAG_FORMAT="THT{}"

echo Deploying to Railway...
railway up --detach

echo Deployment initiated! Check Railway dashboard for progress.
echo Your CTF platform will be available at: https://hackertrouoe-ctf.up.railway.app

pause