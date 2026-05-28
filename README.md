# 🤖 Autonomous CI/CD Healing Agent

[![Project Status: Active](https://img.shields.io/badge/Project%20Status-Active-brightgreen.svg)](https://github.com/your-username/cicd-healing-agent)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python: 3.10+](https://img.shields.io/badge/Python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![Node: 18+](https://img.shields.io/badge/Node-18+-green.svg)](https://nodejs.org/)
[![Docker: Supported](https://img.shields.io/badge/Docker-Supported-blue.svg)](https://www.docker.com/)

A multi-agent autonomous system that automatically detects CI/CD failures in GitHub repositories, analyzes logs, identifies root causes, generates deterministic fixes, tests them in a sandbox, creates pull requests, and retries pipelines intelligently.

---

## 🎯 Key Features

- **Multi-Agent Architecture**: 7 specialized agents working in perfect coordination.
- **Deterministic Fixes**: Template-based fix generation ensures reliable, reproducible solutions (no LLM hallucinations).
- **Sandbox Testing**: Isolated Docker-based execution environment for safe fix validation.
- **GitHub Integration**: Native support for GitHub Apps and Webhooks.
- **Real-time Dashboard**: Modern React-based UI with live updates via WebSockets.
- **Robust State Machine**: Orchestrates complex flows with clear state transitions and error recovery.

---

## 🏗️ Architecture & Flow

### The Multi-Agent System

1.  **Observer Agent**: Normalizes incoming GitHub webhook events.
2.  **Log Analysis Agent**: Highly efficient log parsing using optimized regex patterns.
3.  **Root Cause Agent**: Intelligent mapping of error patterns to resolution strategies.
4.  **Fix Generator Agent**: Uses precise templates to create deterministic code fixes.
5.  **Test Validator Agent**: Executes fixes within an isolated Docker sandbox.
6.  **PR Manager Agent**: Automates branch creation, commits, and Pull Requests.
7.  **Retry Policy Agent**: Manages intelligent pipeline retries based on configurable logic.

### State Transition Logic

```mermaid
graph TD
    RECEIVED(Received) --> LOG_PARSED(Log Parsed)
    LOG_PARSED --> ROOT_CAUSE_IDENTIFIED(Root Cause Identified)
    ROOT_CAUSE_IDENTIFIED --> FIX_GENERATED(Fix Generated)
    FIX_GENERATED --> SANDBOX_TESTED(Sandbox Tested)
    SANDBOX_TESTED --> PR_CREATED(PR Created)
    PR_CREATED --> PIPELINE_RETRIED(Pipeline Retried)
    PIPELINE_RETRIED --> COMPLETED(Completed)
    
    any_state --> FAILED(Failed)
```

---

## 📋 Prerequisites

- **Python**: 3.10 or higher
- **Node.js**: 18.x or higher
- **Docker**: Desktop or Engine with Docker Compose
- **GitHub**: Personal Access Token (PAT) with `repo` and `workflow` scopes

---

## 🚀 Getting Started

### 1. Clone & Setup

```bash
git clone <repository-url>
cd cicd-healing-agent
```

### 2. Configure Environment

Navigate to the `backend` directory and set up your environment:

```bash
cd backend
cp .env.example .env
```

Edit the `.env` file and add your GitHub credentials:

```env
GITHUB_TOKEN=your_github_token_here
```

### 3. Quick Run with Docker Compose

The easiest way to get everything running is using Docker Compose:

```bash
# From the project root
docker-compose up --build -d
```

- **Backend API**: `http://localhost:8000`
- **Frontend Dashboard**: `http://localhost:3000`

### 4. Manual Development Setup

#### Backend (FastAPI)
```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

#### Frontend (React + Vite)
```bash
cd frontend
npm install
npm run dev
```

---

## 📊 Dashboard Overview

The React dashboard provides a comprehensive view of the system's autonomous activities:

-   **Overview**: Key metrics including success rate, total fixes, and PR status.
-   **Timeline**: Visual progression of each pipeline run through the state machine.
-   **Agent Logs**: Granular, real-time logs from each of the 7 agents.
-   **Diff Viewer**: See exactly what the system is proposing to fix.
-   **Controls**: Manage auto-fix thresholds and retry strategies.

---

## 📁 Project Structure

```text
.
├── backend/                # FastAPI Application
│   ├── agents/             # The 7 Specialized Agents
│   ├── orchestrator/       # State Machine logic
│   ├── sandbox/            # Docker runner for tests
│   ├── templates/          # Fix strategy templates
│   ├── database.py         # SQLite persistence
│   └── main.py             # API Entry point
├── frontend/               # React Dashboard
│   ├── src/
│   │   ├── pages/          # Dashboard views
│   │   └── components/     # Reusable UI components
│   └── vite.config.js
├── docker-compose.yml      # Container orchestration
└── PROJECT_SUMMARY.md      # Detailed project delivery notes
```

---

## 🧪 Verification & Testing

### Simulate a GitHub Event
You can test the webhook receiver without actual GitHub integration using `curl`:

```bash
curl -X POST http://localhost:8000/webhook/github \
  -H "Content-Type: application/json" \
  -H "X-GitHub-Event: workflow_run" \
  -d @sample_webhook_payload.json
```

---

## 🛣️ Roadmap

- [ ] **PostgreSQL Support**: Transition from SQLite for higher concurrency.
- [ ] **Multi-Repo Management**: Handle multiple repositories from a single dashboard.
- [ ] **Advanced ML Classification**: Enhance root cause analysis with lightweight local models.
- [ ] **Notification Integrations**: Slack and Microsoft Teams alerts.
- [ ] **Cloud Sandboxes**: Support for ephemeral cloud testing environments.

---

## 📄 License

Distributed under the MIT License. See `LICENSE` for more information.

---

Built with ❤️ for better CI/CD reliability.

