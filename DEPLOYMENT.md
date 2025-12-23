# HireSight Platform - Deployment Guide

This guide provides step-by-step instructions for deploying the HireSight platform to production environments.

## Table of Contents

1. [Prerequisites](#prerequisites)
2. [Local Deployment](#local-deployment)
3. [Railway Database Setup](#railway-database-setup)
4. [Streamlit Cloud Deployment](#streamlit-cloud-deployment)
5. [Environment Variables](#environment-variables)
6. [Post-Deployment Steps](#post-deployment-steps)
7. [Troubleshooting](#troubleshooting)
8. [Monitoring and Maintenance](#monitoring-and-maintenance)

---

## Prerequisites

Before deploying, ensure you have:

- Python 3.9 or higher installed
- Git installed and configured
- GitHub account (for Streamlit Cloud deployment)
- Railway account (for PostgreSQL database)
- Basic knowledge of command line operations

---

## Local Deployment

### Step 1: Clone and Setup

```bash
# Clone the repository
git clone <repository-url>
cd hiresight-platform

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Download spaCy model
python -m spacy download en_core_web_sm
```

### Step 2: Configure Environment Variables

```bash
# Copy the example environment file
cp .env.example .env

# Edit .env with your database credentials
# Use a text editor to update the values
```

Example `.env` configuration for local development:

```env
DB_HOST=localhost
DB_PORT=5432
DB_NAME=hiresight
DB_USER=postgres
DB_PASSWORD=your_local_password
ENVIRONMENT=development
DEBUG=true
```

### Step 3: Setup Local PostgreSQL Database

```bash
# Install PostgreSQL (if not already installed)
# On macOS:
brew install postgresql

# On Ubuntu/Debian:
sudo apt-get install postgresql postgresql-contrib

# On Windows: Download installer from postgresql.org

# Start PostgreSQL service
# On macOS:
brew services start postgresql

# On Ubuntu/Debian:
sudo service postgresql start

# Create database
createdb hiresight

# Or using psql:
psql -U postgres
CREATE DATABASE hiresight;
\q
```

### Step 4: Initialize Database Schema

```bash
# Run database initialization
python -c "from db.database import DatabaseManager; from config.settings import settings; db = DatabaseManager(settings.get_database_url()); db.create_tables()"
```

### Step 5: Ingest Sample Data

```bash
# Verify sample data
python verify_sample_data.py

# Run ingestion
python run_ingestion.py
```

### Step 6: Run the Application

```bash
# Using the startup script (recommended)
python run_app.py

# Or directly with Streamlit
streamlit run app.py
```

The application will be available at `http://localhost:8501`

### Step 7: Test End-to-End

1. Navigate to **Job Listings** tab - verify jobs are displayed
2. Navigate to **Resume Match** tab - upload a test resume and check match scores
3. Navigate to **Market Insights** tab - verify charts are rendered
4. Test all filters and interactions
5. Check browser console for any errors

---

## Railway Database Setup

Railway provides a free PostgreSQL database perfect for production deployment.

### Step 1: Create Railway Account

1. Go to [railway.app](https://railway.app)
2. Sign up with GitHub account
3. Verify your email address

### Step 2: Create PostgreSQL Database

1. Click **"New Project"**
2. Select **"Provision PostgreSQL"**
3. Wait for database to be provisioned (takes ~30 seconds)

### Step 3: Get Database Credentials

1. Click on the PostgreSQL service
2. Go to **"Variables"** tab
3. Copy the following variables:
   - `PGHOST` (Database host)
   - `PGPORT` (Database port, usually 5432)
   - `PGDATABASE` (Database name)
   - `PGUSER` (Database user)
   - `PGPASSWORD` (Database password)
   - `DATABASE_URL` (Complete connection string)

### Step 4: Configure Database Connection

You can use either individual variables or the complete `DATABASE_URL`:

**Option A: Using DATABASE_URL (recommended)**
```env
DATABASE_URL=postgresql://user:password@host:port/database
```

**Option B: Using individual variables**
```env
DB_HOST=your-railway-host.railway.app
DB_PORT=5432
DB_NAME=railway
DB_USER=postgres
DB_PASSWORD=your-railway-password
```

### Step 5: Initialize Railway Database

```bash
# Set environment variable for Railway database
export DATABASE_URL="postgresql://user:password@host:port/database"

# Or set individual variables
export DB_HOST=your-railway-host.railway.app
export DB_PORT=5432
export DB_NAME=railway
export DB_USER=postgres
export DB_PASSWORD=your-railway-password

# Initialize database schema
python -c "from db.database import DatabaseManager; from config.settings import settings; db = DatabaseManager(settings.get_database_url()); db.create_tables()"

# Ingest job data
python run_ingestion.py
```

### Step 6: Verify Database Setup

```bash
# Connect to Railway database using psql
psql "postgresql://user:password@host:port/database"

# Check tables
\dt

# Check job count
SELECT COUNT(*) FROM jobs;

# Check embeddings
SELECT COUNT(*) FROM job_embeddings;

# Exit
\q
```

### Railway Free Tier Limits

- **Storage**: 500 MB
- **Data Transfer**: 5 GB/month
- **Execution Time**: 500 hours/month
- **Connections**: 20 concurrent connections

**Note**: Monitor your usage in the Railway dashboard to avoid service interruptions.

---

## Streamlit Cloud Deployment

Streamlit Cloud provides free hosting for Streamlit applications.

### Step 1: Prepare Repository

1. Ensure all code is committed to GitHub
2. Verify `requirements.txt` is up to date
3. Ensure `.streamlit/config.toml` is committed
4. Add `.env` to `.gitignore` (never commit secrets!)

```bash
# Add to .gitignore
echo ".env" >> .gitignore

# Commit changes
git add .
git commit -m "Prepare for deployment"
git push origin main
```

### Step 2: Create Streamlit Cloud Account

1. Go to [share.streamlit.io](https://share.streamlit.io)
2. Sign in with GitHub account
3. Authorize Streamlit to access your repositories

### Step 3: Deploy Application

1. Click **"New app"**
2. Select your repository
3. Select branch (usually `main`)
4. Set main file path: `app.py`
5. Click **"Deploy"**

### Step 4: Configure Secrets

Streamlit Cloud uses TOML format for secrets instead of environment variables.

1. Go to your app dashboard
2. Click **"Settings"** (⚙️ icon)
3. Go to **"Secrets"** section
4. Add your secrets in TOML format:

```toml
# Database Configuration
[database]
host = "your-railway-host.railway.app"
port = 5432
name = "railway"
user = "postgres"
password = "your-railway-password"

# Application Configuration
[app]
environment = "production"
debug = false
max_resume_size_mb = 5
cache_ttl_minutes = 10
```

### Step 5: Update settings.py for Streamlit Cloud

Modify `config/settings.py` to read from Streamlit secrets:

```python
import os
import streamlit as st

class Settings:
    """Application settings and configuration."""
    
    # Check if running on Streamlit Cloud
    if hasattr(st, 'secrets') and 'database' in st.secrets:
        # Use Streamlit secrets
        DB_HOST = st.secrets["database"]["host"]
        DB_PORT = int(st.secrets["database"]["port"])
        DB_NAME = st.secrets["database"]["name"]
        DB_USER = st.secrets["database"]["user"]
        DB_PASSWORD = st.secrets["database"]["password"]
    else:
        # Use environment variables (local development)
        DB_HOST = os.getenv("DB_HOST", "localhost")
        DB_PORT = int(os.getenv("DB_PORT", "5432"))
        DB_NAME = os.getenv("DB_NAME", "hiresight")
        DB_USER = os.getenv("DB_USER", "postgres")
        DB_PASSWORD = os.getenv("DB_PASSWORD", "")
```

**Note**: This change is already implemented in the current `settings.py` if you're using the latest version.

### Step 6: Verify Deployment

1. Wait for deployment to complete (~2-5 minutes)
2. Click on the app URL provided by Streamlit Cloud
3. Test all features:
   - Job Listings page loads
   - Resume upload works
   - Match scores compute correctly
   - Market insights display properly

### Streamlit Cloud Free Tier Limits

- **Apps**: 1 private app, unlimited public apps
- **Resources**: 1 GB RAM, 1 CPU core per app
- **Storage**: No persistent storage (use external database)
- **Uptime**: Apps sleep after inactivity, wake on access

---

## Environment Variables

### Required Variables

| Variable | Description | Example | Required |
|----------|-------------|---------|----------|
| `DB_HOST` | Database host | `localhost` or Railway host | Yes |
| `DB_PORT` | Database port | `5432` | Yes |
| `DB_NAME` | Database name | `hiresight` | Yes |
| `DB_USER` | Database user | `postgres` | Yes |
| `DB_PASSWORD` | Database password | `your_password` | Yes |

### Optional Variables

| Variable | Description | Default | Example |
|----------|-------------|---------|---------|
| `ENVIRONMENT` | Environment name | `development` | `production` |
| `DEBUG` | Enable debug mode | `true` | `false` |
| `MAX_RESUME_SIZE_MB` | Max upload size | `5` | `10` |
| `CACHE_TTL_MINUTES` | Cache duration | `10` | `15` |
| `BATCH_SIZE` | Embedding batch size | `32` | `64` |
| `SPACY_MODEL` | spaCy model name | `en_core_web_sm` | `en_core_web_md` |
| `SENTENCE_TRANSFORMER_MODEL` | Embedding model | `all-MiniLM-L6-v2` | `all-mpnet-base-v2` |

### Setting Environment Variables

**Local Development (.env file)**
```bash
DB_HOST=localhost
DB_PASSWORD=mypassword
```

**Railway**
1. Go to project settings
2. Click "Variables" tab
3. Add variables using the UI

**Streamlit Cloud (secrets.toml format)**
```toml
[database]
host = "value"
password = "value"
```

**Heroku**
```bash
heroku config:set DB_HOST=value
heroku config:set DB_PASSWORD=value
```

---

## Post-Deployment Steps

### 1. Verify Database Connection

```bash
# Test database connection
python -c "from db.database import DatabaseManager; from config.settings import settings; db = DatabaseManager(settings.get_database_url()); print('Connection successful!' if db else 'Connection failed')"
```

### 2. Check Application Logs

**Streamlit Cloud**:
- Go to app dashboard
- Click "Manage app"
- View logs in real-time

**Local**:
- Check terminal output
- Look for error messages or warnings

### 3. Monitor Performance

- Check page load times
- Verify caching is working (subsequent loads should be faster)
- Monitor database query performance
- Check memory usage

### 4. Test All Features

Create a test checklist:

- [ ] Job listings display correctly
- [ ] Filters work (location, experience, skills)
- [ ] Resume upload accepts PDF and text files
- [ ] Match scores compute correctly
- [ ] Matched/missing skills display properly
- [ ] Market insights charts render
- [ ] External apply links work
- [ ] Session state persists across page navigation
- [ ] Error messages display for invalid inputs

### 5. Setup Monitoring

**Application Monitoring**:
- Monitor Streamlit Cloud dashboard for errors
- Set up uptime monitoring (e.g., UptimeRobot)
- Track user analytics if needed

**Database Monitoring**:
- Monitor Railway dashboard for storage usage
- Check connection count
- Monitor query performance

---

## Troubleshooting

### Common Issues and Solutions

#### Issue: "Connection refused" or "Could not connect to database"

**Solution**:
1. Verify database credentials are correct
2. Check if database service is running
3. Verify network connectivity
4. Check firewall settings
5. Ensure Railway database is not paused

```bash
# Test connection manually
psql "postgresql://user:password@host:port/database"
```

#### Issue: "Module not found" errors

**Solution**:
1. Verify all dependencies are in `requirements.txt`
2. Reinstall dependencies:
```bash
pip install -r requirements.txt --force-reinstall
```
3. Check Python version compatibility

#### Issue: "spaCy model not found"

**Solution**:
```bash
# Download spaCy model
python -m spacy download en_core_web_sm

# Verify installation
python -c "import spacy; nlp = spacy.load('en_core_web_sm'); print('Model loaded successfully')"
```

#### Issue: "Out of memory" errors

**Solution**:
1. Reduce batch size in settings
2. Optimize caching strategy
3. Consider upgrading to paid tier
4. Use lighter ML models

#### Issue: Slow performance

**Solution**:
1. Verify caching is enabled
2. Check database indexes exist
3. Optimize database queries
4. Reduce embedding batch size
5. Use CDN for static assets

#### Issue: Resume upload fails

**Solution**:
1. Check file size limits in config
2. Verify file format is supported
3. Check for corrupted PDF files
4. Ensure sufficient storage space

#### Issue: Embeddings not generating

**Solution**:
1. Check sentence-transformers installation
2. Verify model downloads correctly
3. Check available memory
4. Test with smaller text samples

---

## Monitoring and Maintenance

### Regular Maintenance Tasks

**Daily**:
- Check application uptime
- Monitor error logs
- Verify database connectivity

**Weekly**:
- Review database storage usage
- Check for failed job ingestions
- Monitor API response times
- Review user feedback

**Monthly**:
- Update dependencies (security patches)
- Refresh job data
- Optimize database (VACUUM, ANALYZE)
- Review and archive old data
- Update ML models if needed

### Database Maintenance

```sql
-- Check database size
SELECT pg_size_pretty(pg_database_size('hiresight'));

-- Check table sizes
SELECT 
    schemaname,
    tablename,
    pg_size_pretty(pg_total_relation_size(schemaname||'.'||tablename)) AS size
FROM pg_tables
WHERE schemaname = 'public'
ORDER BY pg_total_relation_size(schemaname||'.'||tablename) DESC;

-- Vacuum and analyze
VACUUM ANALYZE jobs;
VACUUM ANALYZE job_embeddings;

-- Check for missing indexes
SELECT * FROM pg_stat_user_tables WHERE idx_scan = 0;
```

### Backup Strategy

**Railway Database Backup**:
```bash
# Export database
pg_dump "postgresql://user:password@host:port/database" > backup.sql

# Restore database
psql "postgresql://user:password@host:port/database" < backup.sql
```

**Automated Backups**:
- Set up daily automated backups
- Store backups in cloud storage (S3, Google Cloud Storage)
- Test restore process regularly

### Updating the Application

```bash
# Pull latest changes
git pull origin main

# Update dependencies
pip install -r requirements.txt --upgrade

# Run database migrations (if any)
python migrate.py

# Restart application
# Streamlit Cloud: Push to GitHub (auto-deploys)
# Local: Restart streamlit process
```

### Scaling Considerations

**When to scale**:
- Response times > 3 seconds
- Database connections maxed out
- Memory usage > 80%
- Storage > 80% capacity

**Scaling options**:
1. Upgrade Railway database tier
2. Upgrade Streamlit Cloud tier
3. Implement Redis caching
4. Use database read replicas
5. Optimize queries and indexes
6. Implement CDN for static assets

---

## Security Best Practices

1. **Never commit secrets to Git**
   - Use `.env` files locally
   - Use secrets management in production
   - Add `.env` to `.gitignore`

2. **Use strong database passwords**
   - Minimum 16 characters
   - Mix of letters, numbers, symbols
   - Rotate passwords regularly

3. **Enable SSL/TLS**
   - Use HTTPS for all connections
   - Enable SSL for database connections
   - Verify certificates

4. **Keep dependencies updated**
   ```bash
   pip list --outdated
   pip install --upgrade package-name
   ```

5. **Implement rate limiting**
   - Limit resume uploads per session
   - Throttle API requests
   - Monitor for abuse

6. **Sanitize user inputs**
   - Validate file uploads
   - Escape SQL queries (use parameterized queries)
   - Validate all form inputs

---

## Support and Resources

### Documentation
- [Streamlit Documentation](https://docs.streamlit.io)
- [Railway Documentation](https://docs.railway.app)
- [PostgreSQL Documentation](https://www.postgresql.org/docs/)
- [spaCy Documentation](https://spacy.io/usage)
- [Sentence-Transformers Documentation](https://www.sbert.net/)

### Community
- [Streamlit Community Forum](https://discuss.streamlit.io)
- [Railway Discord](https://discord.gg/railway)
- [Stack Overflow](https://stackoverflow.com/questions/tagged/streamlit)

### Getting Help
- Check application logs first
- Search existing issues on GitHub
- Post in community forums
- Contact support if using paid tiers

---

## Conclusion

You should now have a fully deployed HireSight platform running in production. Remember to:

- Monitor application health regularly
- Keep dependencies updated
- Backup database regularly
- Review logs for errors
- Gather user feedback for improvements

For questions or issues, refer to the troubleshooting section or reach out to the development team.

**Happy deploying! 🚀**
