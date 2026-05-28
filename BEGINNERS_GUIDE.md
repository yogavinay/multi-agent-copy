# 🔰 Beginner's Guide: CI/CD Healing Agent

Welcome! This guide will help you get the project up and running even if you have never used these tools before. Follow these steps exactly.

---

## 🛠️ Step 1: Install Required Tools

Before starting, you need to install these three tools on your computer. Click the links and follow the installers:

1.  **Python 3.10+**: [Download here](https://www.python.org/downloads/) (Make sure to check "Add Python to PATH" during installation).
2.  **Node.js 18+**: [Download here](https://nodejs.org/) (The "LTS" version is recommended).
3.  **Docker Desktop**: [Download here](https://www.docker.com/products/docker-desktop/) (This makes running the project MUCH easier).

> [!NOTE]
> After installing, restart your computer to make sure everything is registered correctly.

---

## 🔑 Step 2: Create your GitHub Token

The agent needs permission to talk to GitHub. You need to create a "Personal Access Token":

1.  Log in to your **GitHub** account.
2.  Click your profile picture (top right) → **Settings**.
3.  On the left sidebar, scroll down to **Developer settings**.
4.  Click **Personal access tokens** → **Tokens (classic)**.
5.  Click **Generate new token** → **Generate new token (classic)**.
6.  Give it a name (e.g., "Healing Agent").
7.  **Select these boxes**:
    - `repo` (Check everything under repo)
    - `workflow`
8.  Scroll to the bottom and click **Generate token**.
9.  ⚠️ **COPY THE TOKEN NOW.** You will never see it again.

---

## 🚀 Step 3: Fast Setup (Recommended)

Since you are on Windows, I have created a "magic" script that does most of the hard work for you.

1.  Open the project folder on your computer.
2.  Find the file named `setup.bat`.
3.  **Double-click `setup.bat`**. A black window will open.
4.  Wait for it to finish. It will install all the libraries automatically.
5.  When it finishes, it will say "Setup complete!".

---

## ⚙️ Step 4: Configure the Agent

Now you need to give the agent your secret token:

1.  Open the folder named `backend`.
2.  You will see a file named `.env` (it was created by the setup script).
3.  Right-click `.env` and **Open with Notepad**.
4.  Find the line `GITHUB_TOKEN=your_github_token_here`.
5.  Replace `your_github_token_here` with the token you copied in Step 2.
6.  **Save the file** and close Notepad.

---

## 🏃 Step 5: Start the Project

### The Easiest Way (Docker)
If you have Docker Desktop running:
1.  Open a Terminal (or Command Prompt) in the project root folder.
2.  Type this command and press Enter:
    ```bash
    docker-compose up -d
    ```
3.  Wait a few minutes while it downloads and starts everything.

### The Manual Way (No Docker)
If you don't want to use Docker, you need two terminal windows:

**Window 1 (Backend):**
```bash
cd backend
venv\Scripts\activate
uvicorn main:app --reload
```

**Window 2 (Frontend):**
```bash
cd frontend
npm run dev
```

---

## 📊 Step 6: Access your Dashboard

Once everything is running, open your web browser and go to:
👉 **[http://localhost:3000](http://localhost:3000)**

You should see a beautiful dashboard with charts!

---

## 🧪 Step 7: Do a "Hello World" Test

To see if the agent is working, you can send it a "fake" failure signal:

1.  Open a new Command Prompt.
2.  Copy and paste this command:
    ```bash
    curl -X POST http://localhost:8000/webhook/github -H "Content-Type: application/json" -H "X-GitHub-Event: workflow_run" -d @sample_webhook_payload.json
    ```
3.  Go back to your Dashboard. You should see a new "Pipeline Run" appear in real-time!

---

## ❓ Need Help?
- **Python error?** Make sure you checked "Add to PATH" when installing Python.
- **Port error?** Make sure you don't have another web server running on port 3000 or 8000.
- **Token error?** Double check the scopes (repo and workflow) you selected on GitHub.
