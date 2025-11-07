# Testing Checklist for GitaGPT

## Local Development Testing

### Backend Tests

#### 1. Start the Backend
```bash
cd backend
source ../gita_env/bin/activate  # or your venv
pip install -r requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

#### 2. Health Check Endpoints
```bash
# Basic health check
curl http://localhost:8000/health

# Readiness check (verifies all components initialized)
curl http://localhost:8000/health/ready
```

Expected: Both return 200 status with JSON response

#### 3. Ask Question Endpoint
```bash
curl -X POST http://localhost:8000/ask \
  -H "Content-Type: application/json" \
  -d '{"question": "What is dharma?", "max_context": 3}'
```

Expected: JSON response with `answer`, `sources`, `conversation_id`, `message_id`

#### 4. Rate Limiting Test
Run this bash loop to test rate limiting:
```bash
for i in {1..12}; do
  echo "Request $i:"
  curl -X POST http://localhost:8000/ask \
    -H "Content-Type: application/json" \
    -d "{\"question\": \"Test $i\"}" \
    -w "\nHTTP Status: %{http_code}\n\n"
done
```

Expected: First 10 succeed (200), requests 11-12 fail with 429 (Rate Limit Exceeded)

#### 5. Error Handling Test
```bash
# Test with empty question
curl -X POST http://localhost:8000/ask \
  -H "Content-Type: application/json" \
  -d '{"question": ""}'
```

Expected: Graceful error message with error_id

#### 6. Check Logs
- Verify structured logging output in terminal
- Check that error messages include timestamps and log levels
- Confirm no sensitive data (API keys) in logs

---

### Frontend Tests

#### 1. Start the Frontend
```bash
cd frontend
npm install
npm run dev
```

Visit: http://localhost:3000

#### 2. UI Components Test
- [ ] Page loads without errors
- [ ] Example questions display correctly
- [ ] Clicking example question auto-fills and submits
- [ ] Input field accepts custom questions
- [ ] Send button is disabled when input is empty
- [ ] Loading spinner shows during API call

#### 3. Chat Functionality
- [ ] Ask a question and verify response appears
- [ ] Check that source citations display below answer
- [ ] Click to expand/collapse source citations
- [ ] Verify sources show correct text snippets
- [ ] Test multiple questions in same conversation
- [ ] Verify conversation history persists

#### 4. Responsive Design
- [ ] Open browser dev tools
- [ ] Test mobile view (375px width)
- [ ] Test tablet view (768px width)
- [ ] Test desktop view (1920px width)
- [ ] Verify layout adjusts properly

---

### Integration Tests

#### 1. Docker Compose Test
```bash
# Start both services
docker-compose up --build

# Test in another terminal
curl http://localhost:8000/health
curl http://localhost:3000
```

#### 2. End-to-End Flow
1. Visit frontend (http://localhost:3000)
2. Click an example question
3. Verify answer appears with sources
4. Expand source citations
5. Ask a follow-up question
6. Verify conversation continues

---

## Pre-Deployment Validation

### Environment Configuration
- [ ] `.env.example` exists in root, backend, and frontend
- [ ] `.env` files are in `.gitignore`
- [ ] No `.env` file committed to git
- [ ] All required env vars documented in `.env.example`

### Security Checks
- [ ] API key not hardcoded in any file
- [ ] CORS configured for production domain (not `["*"]`)
- [ ] Rate limiting active and tested
- [ ] Error messages don't expose internal details
- [ ] Health endpoints don't expose sensitive info

### Code Quality
- [ ] No console.log statements in production code
- [ ] All TypeScript types properly defined
- [ ] Python type hints added where appropriate
- [ ] No unused imports
- [ ] Proper error handling in all endpoints

---

## Post-Deployment Testing

### Production Health Checks
```bash
# Replace with your Railway URLs
BACKEND_URL="https://your-backend.railway.app"
FRONTEND_URL="https://your-frontend.railway.app"

# Test backend health
curl $BACKEND_URL/health
curl $BACKEND_URL/health/ready

# Test frontend loads
curl -I $FRONTEND_URL
```

### Production API Tests
```bash
# Test ask endpoint
curl -X POST $BACKEND_URL/ask \
  -H "Content-Type: application/json" \
  -d '{"question": "What is dharma?"}'

# Test rate limiting (run multiple times quickly)
for i in {1..12}; do
  curl -X POST $BACKEND_URL/ask \
    -H "Content-Type: application/json" \
    -d "{\"question\": \"Test $i\"}" \
    -w "\nStatus: %{http_code}\n"
done
```

### Performance Tests
- [ ] First request (cold start): < 10 seconds
- [ ] Subsequent requests: < 5 seconds
- [ ] FAISS index loads successfully on startup
- [ ] No memory leaks after 100 requests

### Monitoring
- [ ] Check Railway logs for errors
- [ ] Verify no rate limit abuse
- [ ] Monitor API key usage in OpenAI dashboard
- [ ] Check for any 500 errors in logs

---

## Automated Test Script

Save this as `backend/test_api.py`:

```python
import requests
import time
import sys

def test_health(base_url):
    """Test health endpoints"""
    print("\n=== Testing Health Endpoints ===")

    # Basic health
    resp = requests.get(f"{base_url}/health")
    assert resp.status_code == 200, f"Health check failed: {resp.status_code}"
    print("✓ /health passed")

    # Readiness
    resp = requests.get(f"{base_url}/health/ready")
    assert resp.status_code == 200, f"Readiness check failed: {resp.status_code}"
    data = resp.json()
    assert data['status'] == 'ready', f"Service not ready: {data}"
    print("✓ /health/ready passed")

def test_ask(base_url):
    """Test ask endpoint"""
    print("\n=== Testing Ask Endpoint ===")

    resp = requests.post(
        f"{base_url}/ask",
        json={"question": "What is dharma?", "max_context": 3}
    )
    assert resp.status_code == 200, f"Ask failed: {resp.status_code}"

    data = resp.json()
    assert "answer" in data, "No answer in response"
    assert "sources" in data, "No sources in response"
    assert len(data['sources']) > 0, "No sources returned"
    print(f"✓ /ask passed: {len(data['sources'])} sources returned")

def test_rate_limiting(base_url):
    """Test rate limiting"""
    print("\n=== Testing Rate Limiting ===")

    success_count = 0
    rate_limited_count = 0

    for i in range(12):
        resp = requests.post(
            f"{base_url}/ask",
            json={"question": f"Test {i}"}
        )

        if resp.status_code == 200:
            success_count += 1
        elif resp.status_code == 429:
            rate_limited_count += 1

        time.sleep(0.5)  # Small delay between requests

    print(f"  Success: {success_count}, Rate Limited: {rate_limited_count}")
    assert rate_limited_count > 0, "Rate limiting not working"
    print("✓ Rate limiting working correctly")

def main():
    base_url = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8000"

    print(f"\n🧪 Testing GitaGPT API at: {base_url}")
    print("=" * 50)

    try:
        test_health(base_url)
        test_ask(base_url)
        test_rate_limiting(base_url)

        print("\n" + "=" * 50)
        print("✅ All tests passed!")
        return 0

    except AssertionError as e:
        print(f"\n❌ Test failed: {e}")
        return 1
    except Exception as e:
        print(f"\n❌ Error: {e}")
        return 1

if __name__ == "__main__":
    sys.exit(main())
```

Run with:
```bash
# Local
python backend/test_api.py

# Production
python backend/test_api.py https://your-backend.railway.app
```

---

## Troubleshooting Common Issues

### Backend won't start
- Check `.env` file exists and has `OPENAI_API_KEY`
- Verify virtual environment is activated
- Run `pip install -r requirements.txt` again
- Check if port 8000 is already in use: `lsof -i :8000`

### Frontend can't connect to backend
- Verify backend is running on port 8000
- Check `NEXT_PUBLIC_API_URL` in `.env`
- Check CORS settings in backend
- Open browser console for error messages

### Rate limiting not working
- Verify SlowAPI is installed: `pip show slowapi`
- Check limiter is attached to app.state
- Test from same IP address

### Sources not displaying
- Check backend response includes `sources` field
- Verify `SourceCitation` component is imported
- Check browser console for TypeScript errors
- Verify `sources` prop is passed correctly

### Railway deployment fails
- Check environment variables are set
- Verify Dockerfile builds locally first
- Check Railway logs for specific error
- Ensure health endpoint returns 200
