# 🎯 START HERE - HireSight Deployment Guide

## What is HireSight?

HireSight is an AI-powered job market intelligence platform that helps job seekers:
- Browse job listings from top Indian companies
- Match their resume to jobs with AI-powered scoring
- Analyze market trends for skills and salaries
- Get personalized job recommendations

**Built with**: Streamlit, PostgreSQL, spaCy, Sentence-BERT

---

## 🚀 Quick Start (Choose Your Path)

### Path 1: Just Want to Run Locally? (5 minutes)

```powershell
# Run this script
.\setup_and_run.ps1

# Choose option 3 (load data + run app)
# App opens at http://localhost:8501
```

**Done! That's it for local testing.**

---

### Path 2: Want to Deploy Online? (30 minutes)

Follow this checklist: **[DEPLOYMENT_STEPS.md](DEPLOYMENT_STEPS.md)**

**Summary:**
1. Push code to GitHub (10 min)
2. Create Railway database (15 min)
3. Deploy to Streamlit Cloud (10 min)
4. Share your live app! 🎉

**Result**: Your app will be live at `https://your-app.streamlit.app`

---

## 📚 Documentation Guide

### For Quick Reference
- **[QUICK_START.md](QUICK_START.md)** - Commands and troubleshooting
- **[DEPLOYMENT_STEPS.md](DEPLOYMENT_STEPS.md)** - Step-by-step checklist

### For Detailed Information
- **[README.md](README.md)** - Full project documentation
- **[GITHUB_DEPLOYMENT_GUIDE.md](GITHUB_DEPLOYMENT_GUIDE.md)** - Complete deployment guide
- **[DEPLOYMENT.md](DEPLOYMENT.md)** - Technical deployment details
- **[DEPLOYMENT_CHECKLIST.md](DEPLOYMENT_CHECKLIST.md)** - Comprehensive checklist

### For Understanding the Code
- **[APP_STRUCTURE.md](APP_STRUCTURE.md)** - Code architecture
- **[INGESTION_GUIDE.md](INGESTION_GUIDE.md)** - Data ingestion process

---

## 🎯 What You Have

### ✅ Complete Features
- 66 job listings (51 jobs + 15 internships)
- Indian companies (Infosys, TCS, Wipro, Flipkart, etc.)
- Salaries in INR (₹3.5 LPA to ₹38 LPA)
- Experience levels: 0-1 years to 8+ years
- AI-powered resume matching
- Market insights with charts
- Working filters and search

### ✅ Ready for Deployment
- All code complete and tested
- Database schema ready
- ML models configured
- Deployment scripts included
- Documentation complete

---

## 🛠️ Tools You'll Need

### Already Have
- ✅ Python 3.10
- ✅ PostgreSQL 18
- ✅ All code in `D:\hiresight`

### Need to Create (Free)
- [ ] GitHub account → [github.com/signup](https://github.com/signup)
- [ ] Railway account → [railway.app](https://railway.app)
- [ ] Streamlit Cloud account → [share.streamlit.io](https://share.streamlit.io)

**All are free for personal projects!**

---

## 📋 Deployment Checklist

### Step 1: GitHub (10 minutes)
```powershell
git init
git add .
git commit -m "Initial commit"
git remote add origin https://github.com/YOUR_USERNAME/hiresight.git
git push -u origin main
```

### Step 2: Railway Database (15 minutes)
1. Create PostgreSQL database
2. Copy credentials
3. Run: `python run_ingestion.py` with Railway credentials

### Step 3: Streamlit Cloud (10 minutes)
1. Deploy app from GitHub
2. Add database secrets
3. Test live app

**Total time: ~30 minutes**

---

## 🎓 Learning Resources

### Streamlit
- [Streamlit Docs](https://docs.streamlit.io)
- [Streamlit Gallery](https://streamlit.io/gallery)
- [Streamlit Forum](https://discuss.streamlit.io)

### Railway
- [Railway Docs](https://docs.railway.app)
- [Railway Discord](https://discord.gg/railway)

### Git & GitHub
- [GitHub Guides](https://guides.github.com)
- [Git Tutorial](https://www.youtube.com/watch?v=RGOj5yH7evk)

---

## ❓ Common Questions

### Q: Do I need to pay anything?
**A:** No! Everything is free:
- GitHub: Free for public repos
- Railway: $5 free credit/month
- Streamlit Cloud: Free for public apps

### Q: How long does deployment take?
**A:** About 30 minutes total if you follow the guide.

### Q: Can I use a custom domain?
**A:** Yes, but requires paid Streamlit Cloud plan ($20/month).

### Q: What if I get stuck?
**A:** Check:
1. [QUICK_START.md](QUICK_START.md) - Troubleshooting section
2. [Streamlit Forum](https://discuss.streamlit.io)
3. [Railway Discord](https://discord.gg/railway)

### Q: Can I add more jobs?
**A:** Yes! Edit `data/sample_jobs.csv` and run ingestion again.

### Q: How do I update my live app?
**A:** Just push to GitHub:
```powershell
git add .
git commit -m "Updates"
git push origin main
```
Streamlit Cloud auto-deploys!

---

## 🎯 Next Steps

### Option A: Test Locally First
1. Run `.\setup_and_run.ps1`
2. Test all features
3. Make any changes you want
4. Then deploy online

### Option B: Deploy Now
1. Open **[DEPLOYMENT_STEPS.md](DEPLOYMENT_STEPS.md)**
2. Follow the checklist
3. Your app will be live in 30 minutes!

---

## 📞 Support

### Documentation
- All guides are in this folder
- Start with [DEPLOYMENT_STEPS.md](DEPLOYMENT_STEPS.md)

### Community Help
- **Streamlit**: [discuss.streamlit.io](https://discuss.streamlit.io)
- **Railway**: [discord.gg/railway](https://discord.gg/railway)
- **General**: [stackoverflow.com](https://stackoverflow.com/questions/tagged/streamlit)

### Issues
- Open an issue on your GitHub repo
- Include error messages and screenshots

---

## 🎉 Ready to Deploy?

### Recommended Path:

1. **Read**: [DEPLOYMENT_STEPS.md](DEPLOYMENT_STEPS.md) (5 min)
2. **Do**: Follow the checklist (30 min)
3. **Share**: Post your live app URL! 🚀

### Quick Commands:

```powershell
# Local testing
.\setup_and_run.ps1

# Deploy to GitHub
git init
git add .
git commit -m "Initial commit"
git remote add origin https://github.com/YOUR_USERNAME/hiresight.git
git push -u origin main

# Then follow Railway + Streamlit Cloud steps in DEPLOYMENT_STEPS.md
```

---

## 📊 Project Stats

- **Lines of Code**: ~3,000+
- **Job Listings**: 66 (51 jobs + 15 internships)
- **Companies**: 20+ top Indian companies
- **Features**: 3 main pages (Listings, Matching, Insights)
- **Technologies**: 8+ (Python, Streamlit, PostgreSQL, spaCy, etc.)
- **Documentation**: 10+ guide files

**This is a complete, production-ready application!**

---

## 🏆 What You'll Achieve

After deployment, you'll have:

✅ **Live web application** accessible from anywhere  
✅ **GitHub portfolio project** to show employers  
✅ **Cloud database** with real data  
✅ **Shareable URL** for your resume/LinkedIn  
✅ **Real-world experience** with modern tech stack  

**Perfect for:**
- Job applications
- Portfolio website
- LinkedIn profile
- Resume projects section
- Learning experience

---

## 🚀 Let's Go!

**Choose your next step:**

- 🏃 **Quick Start**: Run `.\setup_and_run.ps1`
- 📖 **Learn More**: Read [README.md](README.md)
- 🚀 **Deploy Now**: Open [DEPLOYMENT_STEPS.md](DEPLOYMENT_STEPS.md)

**You've got this! 💪**

---

**Questions? Check the guides or ask in the community forums!**

**Good luck with your deployment! 🍀**
