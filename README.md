# HackerTroupe CTF Platform

A complete web-based Capture The Flag (CTF) platform built with Flask, featuring dynamic scoring, real-time leaderboards, and comprehensive admin tools.

## Features

### Core Functionality

- **User Management**: Registration, login, logout with secure password hashing
- **Challenge System**: Multi-category challenges (Web, Crypto, Reverse, Pwn, Forensics, Misc)
- **Dynamic Scoring**: Points decrease as more players solve challenges
- **Real-time Leaderboard**: Live rankings with tiebreaker support
- **File Downloads**: Downloadable challenge files
- **Admin Panel**: Complete challenge and user management

### Security Features

- **CSRF Protection**: All forms protected against CSRF attacks
- **Input Sanitization**: XSS prevention and safe file uploads
- **Rate Limiting**: Nginx-based request limiting
- **Secure Headers**: Security headers for XSS and clickjacking protection
- **Password Security**: bcrypt hashing with secure defaults

### Technical Stack

- **Backend**: Python Flask with SQLAlchemy
- **Database**: PostgreSQL with Redis caching
- **Frontend**: TailwindCSS with responsive design
- **Deployment**: Railway.app (recommended) or Docker Compose with Nginx

## Quick Start

### Prerequisites

- Docker and Docker Compose
- Git

### Installation

1. **Clone the repository**

```bash
git clone <repository-url>
cd CTF-Platform
```

2. **Configure environment variables**

```bash
cp .env.example .env
# Edit .env with your settings
```

3. **Start the platform**

```bash
docker-compose up -d
```

4. **Access the platform**

- Web interface: http://localhost
- Admin login: username `admin`, password `admin123`

## Deployment

This platform can be deployed on **Railway.app** (recommended) or using Docker.

### Quick Deploy on Railway.app ⚡

Railway.app offers the easiest deployment with automatic HTTPS, PostgreSQL database, and scaling:

**Windows:**

```bash
./deploy-railway.bat
```

**Linux/Mac:**

```bash
chmod +x deploy-railway.sh
./deploy-railway.sh
```

**Manual Railway Deployment:**

1. Install Railway CLI: `npm install -g @railway/cli`
2. Login: `railway login`
3. Create project: `railway new --name hackertrouoe-ctf`
4. Add database: `railway add postgresql`
5. Deploy: `railway up`

### Docker Deployment (Self-hosted)

For self-hosting with Docker:

1. Clone the repository
2. Copy `.env.example` to `.env` and configure your settings
3. Run: `docker-compose up -d`
4. Access the platform at `http://localhost`

### Deployment Documentation

- **Railway.app**: See `RAILWAY_DEPLOYMENT.md` for comprehensive Railway deployment guide
- **Docker/VPS**: See `DEPLOYMENT.md` for Docker and VPS deployment options

### First Steps

1. **Change admin password** (Important!)

   - Login with admin/admin123
   - Go to Admin Panel > Users > Edit admin user
   - Change password immediately

2. **Create challenge categories**

   - Admin Panel > Categories > New Category
   - Default categories are pre-created

3. **Add your first challenge**
   - Admin Panel > Challenges > New Challenge
   - Set flag format: `THT{your_flag_here}`

## Configuration

### Environment Variables

Create a `.env` file in the project root:

```env
# Security
SECRET_KEY=your-super-secret-key-change-this-in-production

# Database
DATABASE_URL=postgresql://ctf_user:ctf_password@db:5432/ctf_db

# Redis
REDIS_URL=redis://redis:6379/0

# CTF Settings
CTF_NAME=HackerTroupe CTF
WRONG_FLAG_PENALTY=5
MIN_CHALLENGE_POINTS=50
POINTS_DECAY_RATE=5
```

### Docker Compose Services

- **web**: Flask application (port 5000)
- **db**: PostgreSQL database (port 5432)
- **redis**: Redis cache (port 6379)
- **nginx**: Reverse proxy (ports 80/443)

## Platform Usage

### For Players

1. **Register** an account on the platform
2. **Browse challenges** by category
3. **Submit flags** in format `THT{flag_content}`
4. **Track progress** on the leaderboard
5. **View profile** to see solved challenges

### For Admins

1. **Manage challenges**: Create, edit, activate/deactivate
2. **Upload files**: Attach downloadable files to challenges
3. **Monitor submissions**: View all player submissions
4. **Manage users**: Edit user permissions and scores
5. **View analytics**: Dashboard with competition statistics

### Dynamic Scoring

Points are calculated using the formula:

```
score = max(50, base_points - (solves × 5))
```

- Base points: Set when creating challenge
- Minimum points: 50 (configurable)
- Decay rate: 5 points per solve (configurable)

### Flag Format

All flags must follow the format: `THT{content}`

Examples:

- `THT{simple_flag}`
- `THT{c0mpl3x_fl4g_w1th_numb3rs}`
- `THT{flags-can-have-special-chars!}`

## API Endpoints

### Public Endpoints

- `GET /api/leaderboard` - Get leaderboard data
- `GET /api/challenges` - Get challenges list (requires login)
- `GET /api/challenge/<id>` - Get challenge details (requires login)

### User Endpoints

- `GET /api/user/stats` - Get current user statistics (requires login)

## Security Considerations

### Production Deployment

1. **Change default credentials**

   - Admin password
   - Database passwords
   - Secret keys

2. **Enable SSL/HTTPS**

   - Add SSL certificates to `nginx/ssl/`
   - Uncomment HTTPS configuration in `nginx.conf`

3. **Environment security**

   - Use strong random secret keys
   - Secure database access
   - Regular security updates

4. **Rate limiting**
   - Nginx rate limiting is configured
   - Monitor for abuse patterns

### File Upload Security

- File type restrictions enforced
- File size limits (16MB default)
- Filename sanitization
- No executable file uploads

## Troubleshooting

### Common Issues

1. **Database connection errors**

   ```bash
   docker-compose logs db
   ```

2. **Web application not starting**

   ```bash
   docker-compose logs web
   ```

3. **Nginx proxy issues**
   ```bash
   docker-compose logs nginx
   ```

### Reset Database

```bash
docker-compose down
docker volume rm ctf-platform_postgres_data
docker-compose up -d
```

### Backup and Restore

**Backup:**

```bash
docker exec ctf_db pg_dump -U ctf_user ctf_db > backup.sql
```

**Restore:**

```bash
docker exec -i ctf_db psql -U ctf_user ctf_db < backup.sql
```

## Development

### Local Development

1. **Install dependencies**

```bash
pip install -r requirements.txt
```

2. **Set up database**

```bash
createdb ctf_dev
export DATABASE_URL=postgresql://user:pass@localhost/ctf_dev
```

3. **Run application**

```bash
python run.py
```

### Project Structure

```
CTF-Platform/
├── app/
│   ├── admin/          # Admin panel routes and forms
│   ├── api/           # API endpoints
│   ├── auth/          # Authentication routes
│   ├── main/          # Main application routes
│   ├── static/        # Static files (CSS, JS, images)
│   ├── templates/     # Jinja2 templates
│   ├── __init__.py    # Application factory
│   ├── models.py      # Database models
│   ├── scoring.py     # Scoring system
│   └── security.py    # Security utilities
├── docker/            # Docker configuration files
├── nginx/             # Nginx configuration
├── requirements.txt   # Python dependencies
├── Dockerfile         # Application container
├── docker-compose.yml # Multi-container setup
└── run.py            # Application entry point
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## License

This project is open source and available under the MIT License.

## Support

For issues and questions:

1. Check the troubleshooting section
2. Review logs with `docker-compose logs`
3. Create an issue on the repository

---

**Built for HackerTroupe CTF competitions** 🏆
