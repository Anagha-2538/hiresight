# HireSight Platform - Deployment Checklist

Use this checklist to ensure a smooth deployment process.

## Pre-Deployment Checklist

### Code Preparation
- [ ] All code changes committed to Git
- [ ] All tests passing locally
- [ ] No sensitive data in code (passwords, API keys, etc.)
- [ ] `.env` file added to `.gitignore`
- [ ] `requirements.txt` is up to date
- [ ] `.streamlit/config.toml` is configured
- [ ] Documentation is updated (README.md, DEPLOYMENT.md)

### Local Testing
- [ ] Application runs successfully locally
- [ ] Database connection works
- [ ] All ML models load correctly
- [ ] Job listings display properly
- [ ] Resume upload and matching works
- [ ] Market insights render correctly
- [ ] All filters and interactions work
- [ ] Error handling works as expected
- [ ] Performance is acceptable (page loads < 3 seconds)

### Dependencies
- [ ] Python 3.9+ installed
- [ ] All packages in `requirements.txt` install successfully
- [ ] spaCy model (`en_core_web_sm`) downloads correctly
- [ ] Sentence-transformers model downloads correctly
- [ ] PostgreSQL client tools available (for database setup)

## Railway Database Setup Checklist

### Account Setup
- [ ] Railway account created
- [ ] Email verified
- [ ] Payment method added (if using paid tier)

### Database Creation
- [ ] PostgreSQL database provisioned
- [ ] Database credentials copied:
  - [ ] `PGHOST`
  - [ ] `PGPORT`
  - [ ] `PGDATABASE`
  - [ ] `PGUSER`
  - [ ] `PGPASSWORD`
  - [ ] `DATABASE_URL`
- [ ] Database connection tested locally

### Database Initialization
- [ ] Database schema created (tables: `jobs`, `job_embeddings`)
- [ ] Indexes created on `jobs` table
- [ ] Sample data ingested successfully
- [ ] Job count verified: `SELECT COUNT(*) FROM jobs;`
- [ ] Embeddings count verified: `SELECT COUNT(*) FROM job_embeddings;`
- [ ] Data integrity checked (all jobs have embeddings)

### Database Security
- [ ] Strong password set
- [ ] SSL/TLS enabled
- [ ] Connection limits configured
- [ ] Backup strategy planned

## Streamlit Cloud Deployment Checklist

### Repository Preparation
- [ ] Code pushed to GitHub
- [ ] Repository is public or Streamlit has access
- [ ] Main branch is up to date
- [ ] `.gitignore` excludes sensitive files
- [ ] `app.py` is in repository root

### Streamlit Cloud Setup
- [ ] Streamlit Cloud account created
- [ ] GitHub account connected
- [ ] Repository authorized

### Application Deployment
- [ ] New app created on Streamlit Cloud
- [ ] Repository selected
- [ ] Branch selected (usually `main`)
- [ ] Main file path set to `app.py`
- [ ] App deployed successfully

### Secrets Configuration
- [ ] Secrets added in TOML format
- [ ] Database credentials configured:
  - [ ] `database.host`
  - [ ] `database.port`
  - [ ] `database.name`
  - [ ] `database.user`
  - [ ] `database.password`
- [ ] Secrets saved
- [ ] App restarted with new secrets

### Application Settings
- [ ] App name configured
- [ ] App URL customized (if desired)
- [ ] Python version specified (3.9+)
- [ ] Resource limits reviewed

## Post-Deployment Verification Checklist

### Application Health
- [ ] App URL accessible
- [ ] No errors in Streamlit Cloud logs
- [ ] Application loads within acceptable time
- [ ] All pages render correctly
- [ ] No console errors in browser

### Functionality Testing
- [ ] **Job Listings Page**:
  - [ ] Jobs display correctly
  - [ ] All job details visible (title, company, location, skills, salary)
  - [ ] Filters work (location, experience, skills)
  - [ ] External apply links work
  - [ ] Job selection works

- [ ] **Resume Match Page**:
  - [ ] Job dropdown populates
  - [ ] Resume upload accepts PDF files
  - [ ] Resume upload accepts text files
  - [ ] Resume parsing works
  - [ ] Match score displays correctly
  - [ ] Matched skills show (green badges)
  - [ ] Missing skills show (red badges)
  - [ ] Session caching works (re-selecting same job doesn't re-upload)

- [ ] **Market Insights Page**:
  - [ ] Skill demand chart renders
  - [ ] Salary visualization renders
  - [ ] Charts are interactive
  - [ ] Data is accurate

### Performance Testing
- [ ] Initial page load < 5 seconds
- [ ] Subsequent page loads < 2 seconds (caching works)
- [ ] Resume upload and processing < 10 seconds
- [ ] Match score computation < 3 seconds
- [ ] Charts render < 2 seconds
- [ ] No memory leaks (test multiple operations)

### Database Connectivity
- [ ] Application connects to Railway database
- [ ] Jobs load from database
- [ ] Embeddings retrieve correctly
- [ ] No connection timeout errors
- [ ] Connection pooling works

### Error Handling
- [ ] Invalid resume upload shows error message
- [ ] Empty resume shows error message
- [ ] Large file upload shows error message
- [ ] Database connection failure shows error message
- [ ] Missing data handled gracefully
- [ ] User-friendly error messages display

### Security
- [ ] No secrets exposed in logs
- [ ] No secrets in client-side code
- [ ] HTTPS enabled (Streamlit Cloud default)
- [ ] Database connection uses SSL
- [ ] File upload size limits enforced
- [ ] Input validation works

## Monitoring Setup Checklist

### Application Monitoring
- [ ] Streamlit Cloud dashboard bookmarked
- [ ] Log monitoring configured
- [ ] Error alerts set up (if available)
- [ ] Uptime monitoring configured (e.g., UptimeRobot)

### Database Monitoring
- [ ] Railway dashboard bookmarked
- [ ] Storage usage monitored
- [ ] Connection count monitored
- [ ] Query performance monitored
- [ ] Backup schedule configured

### Performance Monitoring
- [ ] Response time baseline established
- [ ] Memory usage baseline established
- [ ] Database query performance baseline established
- [ ] Caching effectiveness verified

## Documentation Checklist

### User Documentation
- [ ] README.md updated with deployment info
- [ ] DEPLOYMENT.md complete and accurate
- [ ] Environment variables documented
- [ ] Troubleshooting guide available
- [ ] Usage examples provided

### Developer Documentation
- [ ] Code comments are clear
- [ ] Architecture documented
- [ ] API endpoints documented (if any)
- [ ] Database schema documented
- [ ] Deployment process documented

### Operational Documentation
- [ ] Maintenance procedures documented
- [ ] Backup and restore procedures documented
- [ ] Scaling guidelines documented
- [ ] Incident response plan created
- [ ] Contact information updated

## Maintenance Planning Checklist

### Regular Maintenance
- [ ] Daily health checks scheduled
- [ ] Weekly log reviews scheduled
- [ ] Monthly dependency updates scheduled
- [ ] Quarterly security audits scheduled

### Backup Strategy
- [ ] Database backup frequency determined
- [ ] Backup storage location configured
- [ ] Backup retention policy defined
- [ ] Restore procedure tested

### Update Strategy
- [ ] Dependency update process defined
- [ ] Testing procedure for updates defined
- [ ] Rollback procedure defined
- [ ] Downtime communication plan created

## Rollback Plan Checklist

### Preparation
- [ ] Previous working version tagged in Git
- [ ] Database backup created before deployment
- [ ] Rollback procedure documented
- [ ] Rollback tested in staging (if available)

### Rollback Triggers
- [ ] Critical errors in production
- [ ] Performance degradation > 50%
- [ ] Data corruption detected
- [ ] Security vulnerability discovered

### Rollback Procedure
- [ ] Revert to previous Git commit
- [ ] Restore database from backup (if needed)
- [ ] Verify application functionality
- [ ] Notify stakeholders
- [ ] Document rollback reason

## Sign-Off Checklist

### Technical Sign-Off
- [ ] All tests passed
- [ ] All checklists completed
- [ ] No critical issues outstanding
- [ ] Performance meets requirements
- [ ] Security requirements met

### Stakeholder Sign-Off
- [ ] Product owner approval
- [ ] Technical lead approval
- [ ] Security team approval (if applicable)
- [ ] Operations team notified

### Go-Live
- [ ] Deployment date/time confirmed
- [ ] Stakeholders notified
- [ ] Support team briefed
- [ ] Monitoring active
- [ ] Documentation published

---

## Notes

**Deployment Date**: _______________

**Deployed By**: _______________

**Version/Commit**: _______________

**Issues Encountered**: 
- 
- 
- 

**Post-Deployment Actions Required**:
- 
- 
- 

---

## Quick Reference

**Application URL**: _______________

**Railway Dashboard**: https://railway.app/dashboard

**Streamlit Cloud Dashboard**: https://share.streamlit.io

**GitHub Repository**: _______________

**Support Contact**: _______________

---

**Status**: ⬜ Not Started | 🟡 In Progress | ✅ Complete | ❌ Failed

Mark each section as you complete it to track your deployment progress!
