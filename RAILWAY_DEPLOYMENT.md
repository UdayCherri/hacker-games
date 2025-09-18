# Railway.app Deployment Guide for HackerTroupe CTF Platform

Railway.app is a modern hosting platform that makes deploying your CTF platform incredibly simple. With automatic deployments from Git and built-in database services, you can have your platform running in minutes.

## Why Railway.app?

- **Simple Deployment**: Connect your GitHub repo and deploy automatically
- **Built-in Databases**: PostgreSQL and Redis included
- **Automatic Scaling**: Handles traffic spikes automatically
- **Great Developer Experience**: Logs, metrics, and easy management
- **Affordable**: Pay only for what you use

## Prerequisites

1. **Railway Account** - Sign up at [railway.app](https://railway.app)
2. **GitHub Account** - Your code repository
3. **Domain** (optional) - For custom domain setup

## Quick Deployment (5 Minutes)

### Step 1: Prepare Your Repository

1. **Push your CTF platform to GitHub**

```bash
git add .
git commit -m "Initial CTF platform commit"
git push origin main
```

### Step 2: Deploy to Railway

1. **Visit [railway.app](https://railway.app)**
2. **Sign up/Login** with GitHub
3. **Click "New Project"**
4. **Select "Deploy from GitHub repo"**
5. **Choose your CTF platform repository**
6. **Railway will automatically detect it's a Docker project**

### Step 3: Add Database Services

1. **In your Railway project dashboard**
2. **Click "New Service" → "Database" → "PostgreSQL"**
3. **Click "New Service" → "Database" → "Redis"**
4. **Railway will automatically create the databases**

### Step 4: Configure Environment Variables

In your Railway project dashboard:

1. **Click on your web service**
2. **Go to "Variables" tab**
3. **Add these variables:**

```env
SECRET_KEY=your-super-secret-key-change-this-in-production
DATABASE_URL=${{Postgres.DATABASE_URL}}
REDIS_URL=${{Redis.REDIS_URL}}
CTF_NAME=HackerTroupe CTF
WRONG_FLAG_PENALTY=5
MIN_CHALLENGE_POINTS=50
POINTS_DECAY_RATE=5
PORT=5000
```

### Step 5: Deploy

Railway will automatically deploy your application. You'll get a URL like:
`https://your-project-name.up.railway.app`

## Detailed Configuration

### Railway-Specific Files

I'll create the necessary configuration files for Railway deployment.

### Custom Domain Setup

1. **In Railway Dashboard**
2. **Go to your web service**
3. **Click "Settings" → "Domains"**
4. **Add your custom domain**
5. **Update your DNS records as instructed**

### SSL/HTTPS

Railway automatically provides SSL certificates for all deployments. No additional configuration needed!

## Environment Variables

Railway uses environment variables for configuration. Here are the required variables:

### Required Variables

```env
SECRET_KEY=<generate-random-32-char-string>
DATABASE_URL=${{Postgres.DATABASE_URL}}
REDIS_URL=${{Redis.REDIS_URL}}
CTF_NAME=HackerTroupe CTF
PORT=5000
```

### Optional Variables

```env
WRONG_FLAG_PENALTY=5
MIN_CHALLENGE_POINTS=50
POINTS_DECAY_RATE=5
FLASK_ENV=production
```

Railway automatically injects database URLs when you connect services.

## Database Setup

### PostgreSQL Service

1. **Railway automatically creates a PostgreSQL instance**
2. **Database URL is available as `${{Postgres.DATABASE_URL}}`**
3. **No manual setup required**

### Redis Service

1. **Railway automatically creates a Redis instance**
2. **Redis URL is available as `${{Redis.REDIS_URL}}`**
3. **Used for caching and session storage**

## File Storage

For challenge file uploads, Railway provides ephemeral storage. For production:

1. **Use Railway's Volume mounts** (for persistent storage)
2. **Or integrate with cloud storage** (AWS S3, Cloudinary)

## Monitoring and Logs

### Built-in Monitoring

Railway provides:

- **Real-time logs** in the dashboard
- **Metrics and analytics**
- **Resource usage tracking**
- **Deployment history**

### Accessing Logs

1. **Go to your service in Railway dashboard**
2. **Click "Logs" tab**
3. **View real-time application logs**

## Scaling

### Automatic Scaling

Railway automatically scales your application based on:

- **CPU usage**
- **Memory usage**
- **Request volume**

### Manual Scaling

You can also manually configure:

- **Resource limits**
- **Number of replicas**
- **Memory allocation**

## Cost Estimation

### Railway Pricing (as of 2025)

- **Hobby Plan**: $5/month
  - Up to $5 usage included
  - Perfect for small CTFs
- **Pro Plan**: $20/month
  - Up to $20 usage included
  - Better for active competitions

### Usage-Based Pricing

You pay for:

- **CPU time**: ~$10/CPU/month
- **Memory**: ~$10/GB/month
- **Network**: ~$0.10/GB
- **Database storage**: ~$0.25/GB/month

### Typical CTF Costs

- **Small CTF (5-20 users)**: $5-15/month
- **Medium CTF (20-50 users)**: $15-30/month
- **Large CTF (50+ users)**: $30-60/month

## Backup and Recovery

### Database Backups

Railway provides automatic backups for PostgreSQL:

- **Daily automated backups**
- **Point-in-time recovery**
- **Manual backup creation**

### Application Backups

Your code is backed up in Git:

- **All deployments are versioned**
- **Easy rollback to previous versions**
- **Git-based disaster recovery**

## Security

### Built-in Security

Railway provides:

- **HTTPS by default**
- **DDoS protection**
- **Automatic security updates**
- **Network isolation**

### Application Security

Your CTF platform includes:

- **CSRF protection**
- **Input sanitization**
- **Secure session handling**
- **Password hashing**

## Troubleshooting

### Common Issues

1. **Build Failures**

   - Check build logs in Railway dashboard
   - Verify Dockerfile syntax
   - Check dependency installation

2. **Database Connection Issues**

   - Verify `DATABASE_URL` variable is set
   - Check database service status
   - Review connection logs

3. **Memory Issues**
   - Monitor resource usage in dashboard
   - Increase memory limits if needed
   - Optimize application performance

### Getting Help

1. **Railway Documentation**: [docs.railway.app](https://docs.railway.app)
2. **Railway Discord**: Active community support
3. **Railway GitHub**: Report issues and bugs

## Best Practices

### Development Workflow

1. **Develop locally** with Docker
2. **Push to GitHub** when ready
3. **Railway auto-deploys** from main branch
4. **Monitor deployment** in dashboard

### Production Considerations

1. **Use environment variables** for all configuration
2. **Monitor resource usage** regularly
3. **Set up custom domain** for professional appearance
4. **Regular backups** of important data

### Performance Optimization

1. **Enable Redis caching**
2. **Optimize database queries**
3. **Use proper indexing**
4. **Monitor response times**

## Migration from Other Platforms

If you're moving from another platform:

1. **Export your database** from the old platform
2. **Import to Railway PostgreSQL**
3. **Update DNS records** to point to Railway
4. **Test thoroughly** before switching

## Continuous Deployment

Railway automatically deploys when you:

1. **Push to your main branch**
2. **Railway detects changes**
3. **Builds new container**
4. **Deploys with zero downtime**

---

## Quick Start Checklist

- [ ] Create Railway account
- [ ] Connect GitHub repository
- [ ] Add PostgreSQL service
- [ ] Add Redis service
- [ ] Configure environment variables
- [ ] Deploy application
- [ ] Test admin login (admin/admin123)
- [ ] Change admin password
- [ ] Add custom domain (optional)
- [ ] Create first challenges

Your HackerTroupe CTF platform will be live on Railway in minutes! 🚀
