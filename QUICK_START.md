# 🚀 HireSight - Quick Start Guide

## Local Development (Windows)

### Option 1: Using PowerShell Script (Easiest)

```powershell
# Run the setup script
.\setup_and_run.ps1

# Choose option:
# 1 = Load data into database
# 2 = Start the app
# 3 = Do both
```

### Option 2: Manual Commands

```powershell
# Set environment variables
$env:DB_HOST="localhost"
$env:DB_PORT="5432"
$env:DB_NAME="hiresight"
$env:DB_USER="postgres"
$env:DB_PASSWORD="12345"

# Load data (first time only)
python run_ingestion.py

# Run app
streamlit run app.py
```

---

## Deploy to GitHub

```powershell
# Initialize git (if not done)
git init

# Add all files
git add .

# Commit
git commit -m "Initial commit"

# Add remote (replace YOUR_USERNAME)
git remote add origin https://github.com/YOUR_USERNAME/hiresight.git

# Push
git push -u origin main
```

---

## Deploy Online (Free)

### 1. Database (Railway)
1. Go to [railway.app](https://railway.app)
2. Login with GitHub
3. New Project → Provision PostgreSQL
4. Copy credentials from Variables tab

### 2. Load Data to Railway
```powershell
# Set Railway credentials
$env:DB_HOST="your-railway-host.railway.app"
$env:DB_PORT="5432"
$env:DB_NAME="railway"
$env:DB_USER="postgres"
$env:DB_PASSWORD="your-railway-password"

# Run ingestion
python run_ingestion.py
```

### 3. Deploy App (Streamlit Cloud)
1. Go to [share.streamlit.io](https://share.streamlit.io)
2. Login with GitHub
3. New app → Select your repo
4. Main file: `app.py`
5. Add secrets (Settings → Secrets):
```toml
[database]
host = "your-railway-host"
port = 5432
name = "railway"
user = "postgres"
password = "your-password"
```

**Done! Your app is live! 🎉**

---

## Update Your App

```powershell
# Make changes to code

# Commit and push
git add .
git commit -m "Updated features"
git push origin main

# Streamlit Cloud auto-deploys!
```

---

## Troubleshooting

### Database Connection Failed
```powershell
# Check PostgreSQL is running
# Windows: Services → PostgreSQL

# Test connection
psql -U postgres -d hiresight
```

### Module Not Found
```powershell
pip install -r requirements.txt
python -m spacy download en_core_web_sm
```

### Port Already in Use
```powershell
# Kill process on port 8501
netstat -ano | findstr :8501
taskkill /PID <PID> /F

# Or use different port
streamlit run app.py --server.port 8502
```

---

## File Structure

```
hiresight/
├── app.py                    # Main app - START HERE
├── setup_and_run.ps1        # Easy setup script
├── data/sample_jobs.csv     # 66 job listings
├── requirements.txt         # Dependencies
├── README.md               # Full documentation
└── GITHUB_DEPLOYMENT_GUIDE.md  # Deployment guide
```

---

## Key Features

✅ **66 Job Listings** - Indian companies, ₹3.5L-₹38L  
✅ **Resume Matching** - AI-powered match scores  
✅ **Market Insights** - Skills & salary trends  
✅ **Smart Filters** - Location, experience, skills  
✅ **Real Links** - LinkedIn, Naukri, Internshala  

---

## Resources

- 📖 [Full README](README.md)
- 🚀 [Deployment Guide](GITHUB_DEPLOYMENT_GUIDE.md)
- 📋 [Deployment Checklist](DEPLOYMENT_CHECKLIST.md)
- 🔧 [Detailed Deployment](DEPLOYMENT.md)

---

## Support

- **Streamlit**: [discuss.streamlit.io](https://discuss.streamlit.io)
- **Railway**: [discord.gg/railway](https://discord.gg/railway)
- **GitHub Issues**: Open an issue in your repo

---

**Need help? Check the guides above or open an issue!**
