# GitaGPT Deployment Guide

## Quick Deploy to Railway (Recommended)

Railway offers the best free tier for this project with no cold starts and simple setup.

### Prerequisites
- Railway account (sign up at [railway.app](https://railway.app))
- GitHub repository with your code
- OpenAI API key

---

## Step-by-Step Railway Deployment

### 1. Prepare Your Repository

Ensure these files exist in your repo:
- ✅ `.gitignore` (excludes `.env`, `__pycache__`, etc.)
- ✅ `.env.example` (template for environment variables)
- ✅ `backend/Dockerfile` (for backend service)
- ✅ `frontend/Dockerfile` (for frontend service)
- ✅ `backend/requirements.txt` (Python dependencies)
- ✅ `frontend/package.json` (Node dependencies)

Push all changes to GitHub:
```bash
git add .
git commit -m "Prepare for Railway deployment"
git push origin main
```

---

### 2. Deploy Backend Service

#### Create Railway Project
1. Go to [railway.app](https://railway.app) and click **"New Project"**
2. Select **"Deploy from GitHub repo"**
3. Choose your `GitaGPT` repository
4. Railway will auto-detect the monorepo structure

#### Configure Backend Service
1. Click on the detected service (or create new service)
2. Click **"Settings"**
3. Set **"Root Directory"** to `backend`
4. Set **"Healthcheck Path"** to `/health`
5. Save settings

#### Set Environment Variables
1. Go to **"Variables"** tab
2. Add the following variables:

```env
OPENAI_API_KEY=sk-proj-your-actual-key-here
LLM_PROVIDER=openai
ENVIRONMENT=production
API_RATE_LIMIT=10/minute
DATABASE_URL=sqlite:///./gitagpt.db
CHROMA_PERSIST_DIR=chroma_db
FORCE_REBUILD_INDEX=false
```

3. Mark `OPENAI_API_KEY` as **"sealed"** (click the eye icon)
4. Click **"Deploy"** or wait for auto-deploy

#### Get Backend URL
1. After deployment completes, click on your service
2. Go to **"Settings"** → **"Domains"**
3. Click **"Generate Domain"**
4. Copy the URL (e.g., `https://gitagpt-backend-production.up.railway.app`)

---

### 3. Deploy Frontend Service

#### Add Frontend Service
1. In your Railway project, click **"+ New"**
2. Select **"Empty Service"**
3. Connect to the same GitHub repository
4. Railway will detect it's a different service

#### Configure Frontend Service
1. Click on the new service
2. Go to **"Settings"**
3. Set **"Root Directory"** to `frontend`
4. Set **"Build Command"** (if needed): `npm run build`
5. Set **"Start Command"** (if needed): `npm start`
6. Save settings

#### Set Environment Variables
1. Go to **"Variables"** tab
2. Add:

```env
NEXT_PUBLIC_API_URL=https://your-backend-url.railway.app
```

Replace with your actual backend URL from step 2.

3. Click **"Deploy"**

#### Get Frontend URL
1. After deployment, go to **"Settings"** → **"Domains"**
2. Click **"Generate Domain"**
3. Copy the URL (e.g., `https://gitagpt-frontend-production.up.railway.app`)

---

### 4. Update CORS Settings

Now that you have your frontend URL, update the backend CORS settings:

1. Go to backend service in Railway
2. Go to **"Variables"** tab
3. Update `CORS_ORIGINS` to include your frontend URL:

```env
CORS_ORIGINS=https://your-frontend-url.railway.app
```

4. Click **"Redeploy"** on the backend service

---

### 5. Test Your Deployment

#### Test Backend
```bash
# Health check
curl https://your-backend-url.railway.app/health

# Readiness check
curl https://your-backend-url.railway.app/health/ready

# Ask a question
curl -X POST https://your-backend-url.railway.app/ask \
  -H "Content-Type: application/json" \
  -d '{"question": "What is dharma?"}'
```

#### Test Frontend
1. Visit your frontend URL in a browser
2. Click an example question
3. Verify answer appears with source citations
4. Test multiple questions

---

## Alternative: Deploy to Render

### Backend on Render

1. Go to [render.com](https://render.com) and click **"New +"** → **"Web Service"**
2. Connect your GitHub repository
3. Configure:
   - **Name**: `gitagpt-backend`
   - **Root Directory**: `backend`
   - **Environment**: `Python 3`
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
4. Add environment variables (same as Railway)
5. Click **"Create Web Service"**

### Frontend on Render

1. Click **"New +"** → **"Web Service"**
2. Connect your GitHub repository
3. Configure:
   - **Name**: `gitagpt-frontend`
   - **Root Directory**: `frontend`
   - **Environment**: `Node`
   - **Build Command**: `npm install && npm run build`
   - **Start Command**: `npm start`
4. Add environment variables
5. Click **"Create Web Service"**

**Note**: Render free tier has 15-minute sleep timeout (cold starts).

---

## Local Docker Testing

Before deploying, test your Docker setup locally:

```bash
# Build and start both services
docker-compose up --build

# Test in another terminal
curl http://localhost:8000/health
open http://localhost:3000
```

---

## Monitoring Your Deployment

### Railway Dashboard
- **Logs**: View real-time logs for debugging
- **Metrics**: Monitor CPU, memory, network usage
- **Deploy History**: Rollback to previous deploys if needed

### Check Health Regularly
```bash
# Add to cron or use a monitoring service
*/5 * * * * curl https://your-backend-url.railway.app/health
```

### Monitor OpenAI Usage
1. Go to [OpenAI Platform](https://platform.openai.com)
2. Click **"Usage"** to see API costs
3. Set usage limits to avoid unexpected charges

---

## Cost Estimates

### Railway (Recommended)
- **First Month**: $0 (using $5 free credits)
- **Month 2+**: $1-3/month for minimal demo traffic
- **Scaling**: ~$5-10/month if traffic increases

### Render
- **Free Tier**: $0/month but with cold starts
- **Paid Tier**: $7/month minimum (no cold starts)

### OpenAI API
- **GPT-3.5-turbo**: ~$0.002 per request
- **Expected**: $0-5/month for demo usage
- **Rate Limiting**: Keeps costs predictable (10 req/min = max 14,400/day)

**Total Estimated Cost**: $1-10/month

---

## Troubleshooting

### Backend Deployment Fails

**Symptom**: Railway deployment fails or health check fails

**Solutions**:
1. Check Railway logs for specific error
2. Verify all environment variables are set
3. Test Dockerfile builds locally:
   ```bash
   cd backend
   docker build -t gitagpt-backend .
   docker run -p 8000:8000 --env-file .env gitagpt-backend
   ```
4. Ensure health endpoint works: `curl http://localhost:8000/health`

### Frontend Can't Connect to Backend

**Symptom**: Frontend shows connection errors

**Solutions**:
1. Verify `NEXT_PUBLIC_API_URL` is set correctly
2. Check CORS settings in backend include frontend URL
3. Test backend endpoint directly: `curl https://backend-url/health`
4. Check browser console for CORS errors

### Cold Start Timeout

**Symptom**: First request takes very long

**Solutions**:
1. Railway free tier has no cold starts (good!)
2. For Render: Upgrade to paid tier ($7/month) or use a keep-alive service
3. Optimize FAISS index loading in startup

### Rate Limiting Too Strict

**Symptom**: Users hit rate limit quickly

**Solutions**:
1. Update `API_RATE_LIMIT` env var (e.g., `20/minute`)
2. Redeploy backend service
3. Consider using Redis for distributed rate limiting (future)

### High OpenAI Costs

**Symptom**: Unexpected API charges

**Solutions**:
1. Reduce `max_context` in requests (default is 3)
2. Lower rate limit to reduce total requests
3. Set OpenAI usage limits in dashboard
4. Monitor usage regularly

---

## Rollback Procedure

If deployment has issues:

### Railway
1. Go to project dashboard
2. Click on service → **"Deployments"**
3. Find last working deployment
4. Click **"Redeploy"** on that version

### Manual Rollback
```bash
# Revert to previous commit
git log --oneline  # Find good commit
git revert <bad-commit-hash>
git push origin main
```

Railway will auto-deploy the reverted version.

---

## Environment Variables Reference

### Backend Variables

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `OPENAI_API_KEY` | ✅ Yes | - | Your OpenAI API key (starts with `sk-proj-`) |
| `LLM_PROVIDER` | No | `openai` | LLM provider (`openai` or `local`) |
| `ENVIRONMENT` | No | `development` | Environment name (`development`, `production`) |
| `API_RATE_LIMIT` | No | `10/minute` | Rate limit per IP address |
| `CORS_ORIGINS` | No | `*` | Comma-separated list of allowed origins |
| `DATABASE_URL` | No | `sqlite:///./gitagpt.db` | Database connection string |
| `CHROMA_PERSIST_DIR` | No | `chroma_db` | ChromaDB persistence directory |
| `FORCE_REBUILD_INDEX` | No | `false` | Force rebuild vector index on startup |

### Frontend Variables

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `NEXT_PUBLIC_API_URL` | ✅ Yes | - | Backend API URL (must be public) |

---

## Post-Deployment Checklist

- [ ] Backend health check returns 200
- [ ] Frontend loads without errors
- [ ] Example questions work
- [ ] Source citations display correctly
- [ ] Rate limiting is active (test with 11 requests)
- [ ] CORS allows frontend to call backend
- [ ] Error handling is graceful (test invalid inputs)
- [ ] Logs show no critical errors
- [ ] OpenAI API key is working
- [ ] Cold start time is acceptable (< 10s)
- [ ] Update README with deployment URLs
- [ ] Share demo link with others for testing

---

## Next Steps After Deployment

1. **Add Custom Domain** (optional)
   - Railway: Settings → Domains → Add Custom Domain
   - Update CORS to include new domain

2. **Set Up Monitoring** (recommended)
   - Add health check monitoring (e.g., UptimeRobot)
   - Set up error tracking (e.g., Sentry)
   - Monitor OpenAI usage

3. **Optimize Performance**
   - Cache common questions
   - Implement response streaming
   - Add Redis for distributed rate limiting

4. **Add Features**
   - User authentication
   - Analytics dashboard
   - Multi-language support

---

## Getting Help

- **Railway Docs**: https://docs.railway.app
- **Project Issues**: https://github.com/your-username/GitaGPT/issues
- **OpenAI Support**: https://help.openai.com

Happy deploying! 🚀
