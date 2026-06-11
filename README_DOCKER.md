# ChatView Docker Setup

This guide explains how to run ChatView using Docker for reproducible development and production environments.

## Prerequisites

- Docker and Docker Compose installed on your system
- OpenRouter API key (get from https://openrouter.ai/keys)

## Quick Start

1. **Clone the repository and navigate to the project directory:**
   ```bash
   cd chatview
   ```

2. **Create environment file:**
   ```bash
   cp .env.example .env
   ```

3. **Edit the .env file with your actual values:**
   ```bash
   # Required: Your OpenRouter API key
   OPENROUTER_API_KEY=your-openrouter-api-key

   # Optional: Generate a secure Django secret key for production
   SECRET_KEY=your-secure-django-secret-key-here

   # Environment settings
   DJANGO_ENV=production
   DEBUG=False
   ```

4. **Build and run the application:**
   ```bash
   docker-compose up --build
   ```

5. **Access the application:**
   - Web app: http://localhost:8000
   - Admin panel: http://localhost:8000/admin/

## Environment Variables

| Variable | Required | Description |
|----------|----------|-------------|
| `OPENROUTER_API_KEY` | Yes | Your OpenRouter API key for AI chat functionality |
| `SECRET_KEY` | No | Django secret key (auto-generated if not provided) |
| `DJANGO_ENV` | No | Set to 'production' for production deployment |
| `DEBUG` | No | Set to 'False' for production (default: False) |

## Docker Commands

### Development
```bash
# Start services
docker-compose up

# Start in background
docker-compose up -d

# View logs
docker-compose logs -f web

# Stop services
docker-compose down

# Rebuild after code changes
docker-compose up --build
```

### Production
```bash
# Build for production
docker-compose -f docker-compose.yml up --build -d

# Scale services (if needed)
docker-compose up -d --scale web=3
```

### Database Management
```bash
# Access database (SQLite file is in Docker volume)
docker-compose exec web python manage.py dbshell

# Create backup of database
docker-compose exec web python manage.py dumpdata > backup.json

# Restore from backup
docker-compose exec web python manage.py loaddata backup.json
```

### Troubleshooting
```bash
# View container logs
docker-compose logs web

# Access container shell
docker-compose exec web bash

# Check running containers
docker-compose ps

# Clean up (remove containers, networks, volumes)
docker-compose down -v
```

## Data Persistence

- **Database**: SQLite database is stored in a Docker volume (`sqlite_data`)
- **Media files**: User uploads are stored in a Docker volume (`media_data`)
- **Static files**: Collected automatically during container build

## Security Notes

- Never commit your `.env` file to version control
- Use strong, unique secret keys in production
- Keep your OpenRouter API key secure
- The application runs as a non-root user inside the container

## Production Deployment

For production deployment:

1. Set `DEBUG=False` in your `.env` file
2. Use a proper web server (nginx) as reverse proxy
3. Configure proper SSL/TLS certificates
4. Set up proper logging and monitoring
5. Use environment-specific settings for different deployment stages

## File Structure

```
chatview/
├── Dockerfile              # Docker image configuration
├── docker-compose.yml      # Multi-container setup
├── .env.example           # Environment variables template
├── requirements.txt       # Python dependencies
├── manage.py             # Django management script
├── chatview/             # Django project settings
├── accounts/             # User authentication app
├── chat/                 # Main chat functionality
└── llm/                  # OpenRouter integration
