# 🎯 HireSight - AI-Powered Job Market Intelligence Platform

HireSight is an intelligent job market analysis and resume matching platform that helps job seekers make informed career decisions. Built with Streamlit, spaCy, and Sentence-BERT, it provides personalized job recommendations, skill gap analysis, and market insights.

![Python](https://img.shields.io/badge/python-3.9+-blue.svg)
![Streamlit](https://img.shields.io/badge/streamlit-1.28+-red.svg)
![License](https://img.shields.io/badge/license-MIT-green.svg)

## ✨ Features

### 🔍 Job Listings
- Browse 60+ curated job opportunities from top Indian companies
- Filter by location, experience level, and required skills
- Detailed job descriptions with company information
- Direct application links to LinkedIn, Naukri, and Internshala

### 📄 Resume Matching
- Upload your resume (PDF or TXT format)
- Get AI-powered match scores for each job (0-100%)
- See which skills you have vs. what's missing
- Personalized recommendations based on your profile

### 📊 Market Insights
- Top 15 in-demand skills visualization
- Salary trends by experience level (in INR)
- Market statistics and company insights
- Interactive charts powered by Plotly

## 🚀 Quick Start

### Prerequisites
- Python 3.9 or higher
- PostgreSQL database
- Git

### Local Installation

1. **Clone the repository**
```bash
git clone https://github.com/yourusername/hiresight.git
cd hiresight
```

2. **Create virtual environment**
```bash
python -m venv venv

# On Windows:
venv\Scripts\activate

# On macOS/Linux:
source venv/bin/activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
python -m spacy download en_core_web_sm
```

4. **Set up environment variables**
```bash
# Copy example env file
copy .env.example .env  # Windows
# or
cp .env.example .env    # macOS/Linux

# Edit .env with your database credentials
```

Example `.env`:
```env
DB_HOST=localhost
DB_PORT=5432
DB_NAME=hiresight
DB_USER=postgres
DB_PASSWORD=your_password
```

5. **Initialize database**
```bash
# Create database
createdb hiresight

# Run ingestion
python run_ingestion.py
```

6. **Run the application**
```bash
streamlit run app.py
```

Visit `http://localhost:8501` to see the app!

## 🌐 Deployment

### Deploy to Streamlit Cloud (Free)

1. **Push to GitHub**
```bash
git add .
git commit -m "Initial commit"
git push origin main
```

2. **Deploy on Streamlit Cloud**
   - Go to [share.streamlit.io](https://share.streamlit.io)
   - Sign in with GitHub
   - Click "New app"
   - Select your repository
   - Set main file: `app.py`
   - Click "Deploy"

3. **Configure secrets**
   - Go to app settings → Secrets
   - Add database credentials in TOML format:
```toml
[database]
host = "your-db-host"
port = 5432
name = "hiresight"
user = "postgres"
password = "your-password"
```

### Database Setup (Railway - Free Tier)

1. Create account at [railway.app](https://railway.app)
2. Create new PostgreSQL database
3. Copy credentials from Variables tab
4. Use credentials in Streamlit secrets or local `.env`

For detailed deployment instructions, see [DEPLOYMENT.md](DEPLOYMENT.md)

## 📁 Project Structure

```
hiresight/
├── app.py                      # Main Streamlit application
├── config/
│   └── settings.py            # Configuration and settings
├── data/
│   ├── sample_jobs.csv        # Job listings data (66 jobs)
│   └── ingest_jobs.py         # Data ingestion pipeline
├── db/
│   └── database.py            # Database manager with connection pooling
├── ml/
│   ├── embeddings.py          # Sentence-BERT embeddings
│   ├── skill_extractor.py     # spaCy-based skill extraction
│   └── matcher.py             # Resume-job matching algorithm
├── ui/
│   ├── job_listings.py        # Job listings page
│   ├── resume_match.py        # Resume matching page
│   └── insights.py            # Market insights page
├── requirements.txt           # Python dependencies
├── run_ingestion.py          # Standalone ingestion script
└── README.md                 # This file
```

## 🛠️ Technology Stack

- **Frontend**: Streamlit
- **Backend**: Python 3.9+
- **Database**: PostgreSQL
- **NLP**: spaCy (en_core_web_sm)
- **Embeddings**: Sentence-BERT (all-MiniLM-L6-v2)
- **Visualization**: Plotly
- **PDF Processing**: PyPDF2

## 📊 Data

The platform includes 66 curated job listings from top Indian companies:
- **51 full-time jobs** across experience levels (0-1 years to 8+ years)
- **15 internships** in various domains
- **Companies**: Infosys, TCS, Wipro, Accenture, Cognizant, HCL, Flipkart, Swiggy, Paytm, Zomato, PhonePe, and more
- **Roles**: Software Developer, Frontend, Backend, Full Stack, Mobile (Android/iOS), DevOps, QA, Data Science, ML Engineer
- **Salaries**: ₹3.5 LPA to ₹38 LPA (Indian Rupees)

## 🔧 Configuration

Key settings in `config/settings.py`:

```python
# ML Models
SPACY_MODEL = "en_core_web_sm"
SENTENCE_TRANSFORMER_MODEL = "all-MiniLM-L6-v2"

# Performance
BATCH_SIZE = 32
CACHE_TTL_MINUTES = 10

# Upload Limits
MAX_RESUME_SIZE_MB = 5
```

## 🧪 Testing

Run all tests:
```bash
pytest
```

Run specific test files:
```bash
pytest test_resume_parser.py
pytest test_caching_performance.py
```

## 📈 Performance

- **Caching**: Query results cached for 5-10 minutes
- **Connection Pooling**: Efficient database connection management
- **Batch Processing**: Embeddings generated in batches of 32
- **Session State**: Resume data cached within user session

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- [Streamlit](https://streamlit.io/) - Amazing framework for data apps
- [spaCy](https://spacy.io/) - Industrial-strength NLP
- [Sentence-Transformers](https://www.sbert.net/) - State-of-the-art sentence embeddings
- [Plotly](https://plotly.com/) - Interactive visualizations

## 📧 Contact

For questions or support, please open an issue on GitHub.

---

**Built with ❤️ for job seekers in India**
