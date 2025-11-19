# Job Matcher Backend - Railway Deployment

This is the FastAPI backend for the Job Matcher application created with Lovable.dev.

## 🚀 Quick Deploy to Railway

### Option 1: Deploy from GitHub (Recommended)

1. **Push to GitHub:**
   ```bash
   cd lovable_backend
   git init
   git add .
   git commit -m "Initial backend setup"
   git branch -M main
   git remote add origin https://github.com/YOUR_USERNAME/job-matcher-backend.git
   git push -u origin main
   ```

2. **Deploy on Railway:**
   - Go to [railway.app](https://railway.app)
   - Click "New Project" → "Deploy from GitHub repo"
   - Select your `job-matcher-backend` repository
   - Railway will auto-detect FastAPI and deploy

3. **Add Environment Variable:**
   - In Railway dashboard, go to "Variables"
   - Add: `GEMINI_API_KEY` = `your_actual_api_key`

4. **Get Deployment URL:**
   - Railway will provide a URL like: `https://job-matcher-backend-production.up.railway.app`
   - Copy this URL

5. **Update Lovable Frontend:**
   - In your Lovable project, find `src/lib/api.ts`
   - Replace line 5:
     ```typescript
     const API_BASE_URL = 'https://your-backend-url.railway.app';
     ```

### Option 2: Deploy using Railway CLI

1. **Install Railway CLI:**
   ```bash
   npm install -g @railway/cli
   ```

2. **Login & Deploy:**
   ```bash
   cd lovable_backend
   railway login
   railway init
   railway up
   railway variables set GEMINI_API_KEY=your_api_key_here
   ```

3. **Get URL:**
   ```bash
   railway domain
   ```

## 🧪 Test Locally Before Deploying

1. **Install Dependencies:**
   ```bash
   pip install -r requirements.txt
   playwright install chromium
   ```

2. **Create .env file:**
   ```bash
   cp .env.example .env
   # Edit .env and add your GEMINI_API_KEY
   ```

3. **Run Server:**
   ```bash
   uvicorn main:app --reload
   ```

4. **Test Endpoints:**
   - Health: http://localhost:8000/health
   - Docs: http://localhost:8000/docs

   **Test Scraping:**
   ```bash
   curl -X POST http://localhost:8000/api/scrape \
     -H "Content-Type: application/json" \
     -d '{"role": "Software Engineer", "location": "Remote"}'
   ```

   **Test Analysis:**
   ```bash
   curl -X POST http://localhost:8000/api/analyze \
     -H "Content-Type: application/json" \
     -d '{
       "resume": "5 years React experience...",
       "job_description": "Looking for React developer..."
     }'
   ```

## 📁 Project Structure

```
lovable_backend/
├── main.py                 # FastAPI app with routes
├── LOVABLE_SCRAPER.py      # Indeed scraper using Playwright
├── requirements.txt        # Python dependencies
├── Procfile               # Railway/Render deployment config
├── railway.json           # Railway-specific config
├── .env.example           # Environment variables template
└── README.md              # This file
```

## 🔧 Environment Variables

Required:
- `GEMINI_API_KEY` - Your Google Gemini API key
- `PORT` - Port to run on (Railway sets this automatically)

## 🌐 API Endpoints

### GET `/`
Root endpoint with welcome message

### POST `/api/scrape`
Scrape jobs from Indeed
```json
Request:
{
  "role": "Software Engineer",
  "location": "Remote"
}

Response: [
  {
    "id": "indeed_0_12345",
    "title": "Software Engineer",
    "company": "Tech Corp",
    "location": "Remote",
    "salary": "$100k-120k",
    "posted_date": "2 days ago",
    "url": "https://in.indeed.com/...",
    "description": "Job description..."
  }
]
```

### POST `/api/analyze`
Analyze resume match with job
```json
Request:
{
  "resume": "Your full resume text...",
  "job_description": "Job description text..."
}

Response:
{
  "match_score": 85,
  "skills_to_improve": ["Docker", "Kubernetes"],
  "great_matches": ["React", "TypeScript"],
  "analysis_summary": "Strong match with 85% compatibility..."
}
```

### GET `/health`
Health check endpoint
```json
Response:
{
  "status": "healthy",
  "gemini_api": "configured"
}
```

## 🐛 Troubleshooting

### Issue: Playwright not installed
```bash
# Run this after deployment
playwright install chromium
```

### Issue: Scraping returns empty array
- Check if Indeed is accessible from Railway's region
- Try different search terms (e.g., "React Developer" instead of "Reactjs")
- Verify selectors haven't changed (Indeed updates their HTML frequently)

### Issue: Gemini API errors
- Verify API key is correct
- Check quota limits in Google AI Studio
- Ensure API key has Gemini access enabled

### Issue: CORS errors
- CORS is set to allow all origins (`*`) for development
- In production, update `allow_origins` in `main.py` to your Lovable domain

## 📊 Performance

- **Scraping time:** 15-20 seconds for 10 jobs
- **Analysis time:** 5-10 seconds per job
- **Total time:** ~25-30 seconds per search

## 🔐 Security Notes

- Never commit `.env` file with real API keys
- In production, restrict CORS to your Lovable domain only
- Add rate limiting if exposing publicly
- Monitor Gemini API usage to avoid quota exhaustion

## 📝 Next Steps

After deploying:
1. ✅ Copy Railway deployment URL
2. ✅ Update Lovable frontend API URL
3. ✅ Test scraping and analysis
4. ✅ Monitor Railway logs for errors
5. ✅ Set up custom domain (optional)

Need help? Check Railway docs or Lovable community!
