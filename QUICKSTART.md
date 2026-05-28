# Quick Start Guide

## 🚀 5-Minute Setup

### Option 1: Docker Compose (Easiest)

```bash
# 1. Clone and navigate
cd cicd-healing-agent

# 2. Create backend/.env file
cd backend
echo "GITHUB_TOKEN=your_token_here" > .env
cd ..

# 3. Start everything
docker-compose up -d

# 4. Access dashboard
open http://localhost:3000
```

### Option 2: Manual Setup

```bash
# 1. Backend
cd backend
pip install -r requirements.txt
echo "GITHUB_TOKEN=your_token_here" > .env
uvicorn main:app --reload

# 2. Frontend (new terminal)
cd frontend
npm install
npm run dev

# 3. Access dashboard
open http://localhost:3000
```

## 🔑 Getting GitHub Token

1. Go to GitHub → Settings → Developer settings → Personal access tokens
2. Click "Generate new token (classic)"
3. Select scopes:
   - `repo` (full control)
   - `workflow` (update GitHub Actions)
4. Copy token and add to `backend/.env`

## 📡 Setting Up Webhook

1. Go to your repository → Settings → Webhooks
2. Click "Add webhook"
3. Payload URL: `http://your-server:8000/webhook/github`
4. Content type: `application/json`
5. Events: Select `workflow_run` and `check_run`
6. Click "Add webhook"

## 🧪 Testing

### Test Webhook Locally

```bash
curl -X POST http://localhost:8000/webhook/github \
  -H "Content-Type: application/json" \
  -H "X-GitHub-Event: workflow_run" \
  -d @sample_webhook_payload.json
```

### View Dashboard

- Overview: http://localhost:3000
- API Docs: http://localhost:8000/docs
- Health: http://localhost:8000/health

## ✅ Verification

1. **Backend Running**: `curl http://localhost:8000/health`
2. **Frontend Running**: Open http://localhost:3000
3. **Database Created**: Check for `backend/cicd_healing.db`
4. **WebSocket Connected**: Check connection indicator in dashboard

## 🐛 Common Issues

**Port already in use:**
```bash
# Change ports in docker-compose.yml or use different ports
```

**GitHub token invalid:**
- Verify token has correct scopes
- Check token hasn't expired
- Ensure token is in `.env` file

**Webhook not receiving events:**
- Verify webhook URL is accessible
- Check GitHub webhook delivery logs
- Ensure events are selected correctly

## 📚 Next Steps

- Read full [README.md](README.md)
- Configure fix templates in `backend/templates/fix_templates.json`
- Customize retry policies in `backend/agents/retry_policy_agent.py`
- Add more error patterns in `backend/agents/log_analysis_agent.py`

