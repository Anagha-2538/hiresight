# ✅ HireSight Deployment - Step-by-Step Checklist

Follow these steps in order to deploy your app successfully.

---

## ☑️ Pre-Deployment Checklist

- [ ] PostgreSQL installed and running locally
- [ ] Python 3.9+ installed
- [ ] Git installed
- [ ] GitHub account created
- [ ] All dependencies installed (`pip install -r requirements.txt`)
- [ ] spaCy model downloaded (`python -m spacy download en_core_web_sm`)
- [ ] Local database working (test with `.\setup_and_run.ps1`)

---

## 📦 Step 1: Push to GitHub (10 minutes)

### 1.1 Create GitHub Repository

- [ ] Go to [github.com](https://github.com)
- [ ] Click "+" → "New repository"
- [ ] Name: `hiresight`
- [ ] Description: "AI-Powered Job Market Intelligence Platform"
- [ ] Visibility: **Public** (required for free Streamlit hosting)
- [ ] **DO NOT** check "Initialize with README"
- [ ] Click "Create repository"

### 1.2 Push Your Code

Open PowerShell in `D:\hiresight` and run:

```powershell
# Initialize git (if not done)
git init

# Add all files
git add .

# Commit
git commit -m "Initial commit: HireSight platform with 66 job listings"

# Add remote (REPLACE YOUR_USERNAME!)
git remote add origin https://github.com/YOUR_USERNAME/hiresight.git

# Push to GitHub
git branch -M main
git push -u origin main
```

**If asked for credentials:**
- Username: Your GitHub username
- Password: Use a Personal Access Token (not your password)
  - GitHub → Settings → Developer settings → Personal access tokens → Generate new token
  - Select scope: `repo`
  - Copy token and use as password

### 1.3 Verify

- [ ] Go to `https://github.com/YOUR_USERNAME/hiresight`
- [ ] All files visible on GitHub
- [ ] README.md displays properly

**✅ GitHub setup complete!**

---

## 🗄️ Step 2: Setup Railway Database (15 minutes)

### 2.1 Create Railway Account

- [ ] Go to [railway.app](https://railway.app)
- [ ] Click "Login" → "Login with GitHub"
- [ ] Authorize Railway

### 2.2 Create PostgreSQL Database

- [ ] Click "New Project"
- [ ] Select "Provision PostgreSQL"
- [ ] Wait 30 seconds for provisioning

### 2.3 Copy Database Credentials

- [ ] Click on PostgreSQL service card
- [ ] Go to "Variables" tab
- [ ] Copy these values to a text file:

```
PGHOST: ___________________________________
PGPORT: 5432
PGDATABASE: railway
PGUSER: postgres
PGPASSWORD: ___________________________________
```

**⚠️ IMPORTANT: Save these credentials! You'll need them next.**

### 2.4 Load Data into Railway Database

Open PowerShell and run (replace with YOUR credentials):

```powershell
# Set Railway database credentials
$env:DB_HOST="your-railway-host.railway.app"
$env:DB_PORT="5432"
$env:DB_NAME="railway"
$env:DB_USER="postgres"
$env:DB_PASSWORD="your-long-railway-password"

# Run ingestion (takes 2-3 minutes)
python run_ingestion.py
```

**Wait for:**
```
✓ All jobs have embeddings stored!
SUCCESS: Ingestion and verification complete!
```

### 2.5 Verify Database

- [ ] Ingestion completed successfully
- [ ] Shows "66 jobs" in database
- [ ] Shows "66 jobs with embeddings"

**✅ Railway database ready!**

---

## 🌐 Step 3: Deploy to Streamlit Cloud (10 minutes)

### 3.1 Create Streamlit Cloud Account

- [ ] Go to [share.streamlit.io](https://share.streamlit.io)
- [ ] Click "Sign in"
- [ ] Choose "Continue with GitHub"
- [ ] Authorize Streamlit

### 3.2 Deploy Your App

- [ ] Click "New app" button
- [ ] Repository: Select `YOUR_USERNAME/hiresight`
- [ ] Branch: `main`
- [ ] Main file path: `app.py`
- [ ] Click "Deploy!"

**The app will start deploying (takes 2-5 minutes).**

### 3.3 Configure Database Secrets

**CRITICAL STEP - Don't skip this!**

While the app is deploying:

- [ ] Click "⚙️ Settings" icon (bottom right)
- [ ] Go to "Secrets" section
- [ ] Paste this (replace with YOUR Railway credentials):

```toml
[database]
host = "your-railway-host.railway.app"
port = 5432
name = "railway"
user = "postgres"
password = "your-long-railway-password-here"

[app]
environment = "production"
debug = false
```

- [ ] Click "Save"
- [ ] App will automatically restart

### 3.4 Wait for Deployment

- [ ] Watch logs scroll
- [ ] Wait for "Your app is live!" message
- [ ] Takes 3-5 minutes total

### 3.5 Test Your Live App

- [ ] Click on app URL
- [ ] Job Listings page loads
- [ ] See 66 jobs displayed
- [ ] Filters work (location, experience, skills)
- [ ] Resume Match page works
- [ ] Upload a test resume (PDF or TXT)
- [ ] Match scores display
- [ ] Market Insights page loads
- [ ] Charts display correctly

**✅ App is live!**

---

## 🎉 Step 4: Share Your App

### Your App URL

```
https://YOUR_USERNAME-hiresight-app-RANDOM.streamlit.app
```

### Share It!

- [ ] Copy your app URL
- [ ] Share on LinkedIn
- [ ] Add to your resume/portfolio
- [ ] Share with friends
- [ ] Post on Twitter/social media

### Customize (Optional)

- [ ] Streamlit Cloud → Settings → General
- [ ] Change app name
- [ ] Customize URL slug

**✅ Deployment complete!**

---

## 📊 Step 5: Monitor Your App

### Streamlit Cloud Dashboard

- [ ] Bookmark: [share.streamlit.io](https://share.streamlit.io)
- [ ] Check logs regularly
- [ ] Monitor resource usage
- [ ] Check for errors

### Railway Dashboard

- [ ] Bookmark: [railway.app/dashboard](https://railway.app/dashboard)
- [ ] Monitor database storage
- [ ] Check connection count
- [ ] Watch for usage limits

---

## 🔄 Step 6: Update Your App

### Make Changes

```powershell
# Edit your code

# Commit changes
git add .
git commit -m "Description of changes"

# Push to GitHub
git push origin main
```

**Streamlit Cloud will automatically redeploy!**

### Update Job Data

```powershell
# Edit data/sample_jobs.csv

# Set Railway credentials
$env:DB_HOST="your-railway-host"
$env:DB_PORT="5432"
$env:DB_NAME="railway"
$env:DB_USER="postgres"
$env:DB_PASSWORD="your-password"

# Run ingestion
python run_ingestion.py
```

**Live app will show new data immediately!**

---

## ⚠️ Troubleshooting

### App Shows "Database Connection Failed"

**Fix:**
1. Go to Streamlit Cloud → Settings → Secrets
2. Verify credentials are correct
3. Check Railway database is running
4. Click "Reboot app"

### App is Slow or Sleeping

**Explanation:**
- Free tier apps sleep after 7 days of inactivity
- They wake up when someone visits (takes 10-20 seconds)
- This is normal for free tier

**Fix:**
- Visit your app regularly
- Or upgrade to paid tier for always-on

### Railway Database Full

**Fix:**
1. Check Railway dashboard → PostgreSQL → Metrics
2. Free tier has 500 MB limit
3. Delete old data or upgrade

### Can't Push to GitHub

**Fix:**
```powershell
# Use Personal Access Token
# GitHub → Settings → Developer settings → Personal access tokens
# Generate new token with 'repo' scope
# Use token as password when pushing
```

---

## 📈 Free Tier Limits

### Streamlit Cloud
- ✅ Unlimited public apps
- ✅ 1 GB RAM per app
- ⚠️ Apps sleep after inactivity
- ⚠️ 1 concurrent user for private apps

### Railway
- ✅ $5 free credit/month
- ✅ 500 MB storage
- ✅ 5 GB data transfer/month
- ⚠️ Database pauses after inactivity

**Perfect for portfolio projects!**

---

## 🎯 Success Criteria

Your deployment is successful when:

- ✅ Code is on GitHub
- ✅ Database is on Railway with 66 jobs
- ✅ App is live on Streamlit Cloud
- ✅ All features work (listings, matching, insights)
- ✅ You can share the URL with others
- ✅ App loads in under 5 seconds

---

## 📞 Need Help?

### Resources
- 📖 [GITHUB_DEPLOYMENT_GUIDE.md](GITHUB_DEPLOYMENT_GUIDE.md) - Detailed guide
- 📖 [DEPLOYMENT.md](DEPLOYMENT.md) - Technical documentation
- 📖 [QUICK_START.md](QUICK_START.md) - Quick reference

### Support
- **Streamlit**: [discuss.streamlit.io](https://discuss.streamlit.io)
- **Railway**: [discord.gg/railway](https://discord.gg/railway)
- **GitHub**: Open an issue in your repo

---

## 🎊 Congratulations!

You've successfully deployed HireSight! 

**Your app is now:**
- 🌐 Live on the internet
- 📱 Accessible from any device
- 🔗 Shareable with anyone
- 💼 Ready for your portfolio

**Next steps:**
1. Share your app URL
2. Add to LinkedIn/resume
3. Get feedback from users
4. Keep improving!

---

**Deployment Date**: _______________

**App URL**: _______________

**GitHub Repo**: _______________

**Status**: 🎉 DEPLOYED!
