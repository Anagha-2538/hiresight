# 🚀 GitHub & Deployment Guide for HireSight

This guide will walk you through pushing your project to GitHub and deploying it online.

## Part 1: Push to GitHub

### Step 1: Initialize Git Repository (if not already done)

Open PowerShell in your project directory (`D:\hiresight`) and run:

```powershell
# Check if git is already initialized
git status

# If not initialized, run:
git init
```

### Step 2: Create GitHub Repository

1. Go to [github.com](https://github.com)
2. Click the **"+"** icon in top right → **"New repository"**
3. Fill in details:
   - **Repository name**: `hiresight` (or your preferred name)
   - **Description**: "AI-Powered Job Market Intelligence Platform"
   - **Visibility**: Choose **Public** or **Private**
   - **DO NOT** check "Initialize with README" (we already have one)
4. Click **"Create repository"**

### Step 3: Add Files to Git

```powershell
# Add all files
git add .

# Check what will be committed
git status

# Commit the files
git commit -m "Initial commit: HireSight platform with 66 job listings"
```

### Step 4: Connect to GitHub and Push

Replace `YOUR_USERNAME` with your GitHub username:

```powershell
# Add remote repository
git remote add origin https://github.com/YOUR_USERNAME/hiresight.git

# Verify remote was added
git remote -v

# Push to GitHub
git branch -M main
git push -u origin main
```

**If prompted for credentials:**
- Username: Your GitHub username
- Password: Use a **Personal Access Token** (not your password)
  - Go to GitHub → Settings → Developer settings → Personal access tokens → Generate new token
  - Select scopes: `repo` (full control)
  - Copy the token and use it as password

### Step 5: Verify on GitHub

1. Go to `https://github.com/YOUR_USERNAME/hiresight`
2. You should see all your files!

---

## Part 2: Deploy Database (Railway)

### Step 1: Create Railway Account

1. Go to [railway.app](https://railway.app)
2. Click **"Login"** → **"Login with GitHub"**
3. Authorize Railway to access your GitHub

### Step 2: Create PostgreSQL Database

1. Click **"New Project"**
2. Select **"Provision PostgreSQL"**
3. Wait 30 seconds for provisioning

### Step 3: Get Database Credentials

1. Click on the **PostgreSQL** service card
2. Go to **"Variables"** tab
3. You'll see these variables - **COPY THEM**:
   - `PGHOST` (example: `containers-us-west-123.railway.app`)
   - `PGPORT` (usually `5432`)
   - `PGDATABASE` (usually `railway`)
   - `PGUSER` (usually `postgres`)
   - `PGPASSWORD` (long random string)

**Save these credentials** - you'll need them for deployment!

### Step 4: Initialize Database

On your local machine, set environment variables and run ingestion:

```powershell
# Set Railway database credentials
$env:DB_HOST="your-railway-host.railway.app"
$env:DB_PORT="5432"
$env:DB_NAME="railway"
$env:DB_USER="postgres"
$env:DB_PASSWORD="your-railway-password"

# Run ingestion to populate Railway database
python run_ingestion.py
```

This will take 2-3 minutes to:
- Create tables in Railway database
- Load 66 job listings
- Generate embeddings
- Store everything in the cloud

---

## Part 3: Deploy to Streamlit Cloud (Free Hosting)

### Step 1: Create Streamlit Cloud Account

1. Go to [share.streamlit.io](https://share.streamlit.io)
2. Click **"Sign in"**
3. Choose **"Continue with GitHub"**
4. Authorize Streamlit to access your repositories

### Step 2: Deploy Your App

1. Click **"New app"** button
2. Fill in the form:
   - **Repository**: Select `YOUR_USERNAME/hiresight`
   - **Branch**: `main`
   - **Main file path**: `app.py`
3. Click **"Deploy!"**

The app will start deploying (takes 2-5 minutes).

### Step 3: Configure Database Secrets

**IMPORTANT**: Your app will fail initially because it doesn't have database credentials.

1. While the app is deploying, click the **"⚙️ Settings"** icon (bottom right)
2. Go to **"Secrets"** section
3. Paste this configuration (replace with YOUR Railway credentials):

```toml
[database]
host = "containers-us-west-123.railway.app"
port = 5432
name = "railway"
user = "postgres"
password = "your-long-railway-password-here"

[app]
environment = "production"
debug = false
```

4. Click **"Save"**
5. The app will automatically restart with the new secrets

### Step 4: Wait for Deployment

- First deployment takes 3-5 minutes
- You'll see logs scrolling
- Wait for: **"Your app is live!"** message

### Step 5: Test Your Live App!

1. Click on the app URL (something like `https://your-app-name.streamlit.app`)
2. Test all features:
   - ✅ Job Listings page loads
   - ✅ Filters work
   - ✅ Resume Match page works
   - ✅ Market Insights displays charts

**Congratulations! Your app is now live! 🎉**

---

## Part 4: Share Your App

### Your App URL

Your app will be available at:
```
https://YOUR_USERNAME-hiresight-app-RANDOM.streamlit.app
```

You can customize the URL in Streamlit Cloud settings.

### Share Links

Share your app with:
- Friends and family
- On LinkedIn
- In your resume/portfolio
- On Twitter/social media

### Custom Domain (Optional)

Streamlit Cloud allows custom domains on paid plans:
1. Buy a domain (e.g., from Namecheap, GoDaddy)
2. Upgrade to Streamlit Cloud paid plan
3. Configure DNS settings
4. Your app will be at `hiresight.yourdomain.com`

---

## Part 5: Update Your App

### Making Changes

When you want to update your app:

```powershell
# Make your changes to the code

# Commit changes
git add .
git commit -m "Description of changes"

# Push to GitHub
git push origin main
```

**Streamlit Cloud will automatically redeploy** when you push to GitHub!

### Update Database Data

To update job listings:

1. Edit `data/sample_jobs.csv`
2. Run ingestion locally with Railway credentials:
```powershell
$env:DB_HOST="your-railway-host"
$env:DB_PORT="5432"
$env:DB_NAME="railway"
$env:DB_USER="postgres"
$env:DB_PASSWORD="your-password"

python run_ingestion.py
```
3. The live app will immediately show new data!

---

## Part 6: Monitoring & Maintenance

### Check App Status

1. Go to [share.streamlit.io](https://share.streamlit.io)
2. Click on your app
3. View:
   - **Logs**: See what's happening
   - **Metrics**: CPU, memory usage
   - **Settings**: Update secrets, reboot app

### Check Database Status

1. Go to [railway.app/dashboard](https://railway.app/dashboard)
2. Click on your PostgreSQL service
3. View:
   - **Metrics**: Storage, connections
   - **Logs**: Database activity
   - **Variables**: Credentials

### Common Issues

**Issue: App shows "Database connection failed"**
- Solution: Check secrets in Streamlit Cloud settings
- Verify Railway database is running
- Check credentials are correct

**Issue: App is slow**
- Solution: Railway free tier has limits
- Consider upgrading if you get many users
- Check database query performance

**Issue: "App is sleeping"**
- Solution: Streamlit Cloud apps sleep after inactivity
- They wake up when someone visits (takes 10-20 seconds)
- Upgrade to paid plan for always-on apps

---

## Part 7: Free Tier Limits

### Streamlit Cloud (Free)
- ✅ 1 private app OR unlimited public apps
- ✅ 1 GB RAM
- ✅ 1 CPU core
- ⚠️ Apps sleep after inactivity
- ⚠️ Limited to 1 concurrent user for private apps

### Railway (Free)
- ✅ $5 free credit per month
- ✅ 500 MB storage
- ✅ 5 GB data transfer
- ⚠️ Database pauses after inactivity
- ⚠️ Limited to 20 concurrent connections

**Both are perfect for portfolio projects and demos!**

---

## Part 8: Upgrade Options (Optional)

### When to Upgrade

Consider upgrading if:
- You get 100+ daily users
- App needs to be always-on
- You need more storage
- You want custom domain
- You need faster performance

### Streamlit Cloud Pricing
- **Free**: $0/month (1 private app)
- **Starter**: $20/month (3 private apps, always-on)
- **Team**: $250/month (10 apps, priority support)

### Railway Pricing
- **Free**: $5 credit/month
- **Developer**: $10/month (more resources)
- **Team**: $20/month (team features)

---

## Part 9: Backup Your Work

### Backup Database

```powershell
# Export Railway database
pg_dump "postgresql://user:password@host:port/database" > backup.sql
```

### Backup Code

Your code is already backed up on GitHub! But you can also:

```powershell
# Create a backup branch
git checkout -b backup-2024-12-23
git push origin backup-2024-12-23

# Or download a ZIP from GitHub
# Go to your repo → Code → Download ZIP
```

---

## Part 10: Next Steps

### Enhance Your App

Ideas for improvements:
1. **Add more jobs**: Scrape from LinkedIn/Naukri APIs
2. **User accounts**: Let users save favorite jobs
3. **Email alerts**: Notify users of new matching jobs
4. **Resume builder**: Help users improve their resumes
5. **Interview prep**: Add interview questions for each role
6. **Salary negotiation**: Add salary negotiation tips
7. **Company reviews**: Integrate Glassdoor data
8. **Job alerts**: Email/SMS notifications for new jobs

### Promote Your App

1. **LinkedIn**: Post about your project
2. **GitHub**: Add topics/tags to your repo
3. **Reddit**: Share in r/cscareerquestions, r/india
4. **Twitter**: Tweet with #100DaysOfCode
5. **Dev.to**: Write a blog post about building it
6. **YouTube**: Create a demo video
7. **Portfolio**: Add to your personal website

### Learn More

- [Streamlit Documentation](https://docs.streamlit.io)
- [Railway Documentation](https://docs.railway.app)
- [PostgreSQL Tutorial](https://www.postgresqltutorial.com/)
- [Git & GitHub Tutorial](https://www.youtube.com/watch?v=RGOj5yH7evk)

---

## 🎉 Congratulations!

You now have:
- ✅ Code on GitHub
- ✅ Database on Railway
- ✅ Live app on Streamlit Cloud
- ✅ A portfolio project to show employers!

**Your app URL**: `https://your-app.streamlit.app`

Share it with the world! 🚀

---

## Need Help?

If you encounter issues:

1. **Check logs**: Streamlit Cloud → Your App → Logs
2. **Check database**: Railway → PostgreSQL → Logs
3. **Google the error**: Most errors have solutions online
4. **Ask on forums**:
   - [Streamlit Community](https://discuss.streamlit.io)
   - [Stack Overflow](https://stackoverflow.com/questions/tagged/streamlit)
   - [Railway Discord](https://discord.gg/railway)

Good luck! 🍀
