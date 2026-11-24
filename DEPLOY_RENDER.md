# 🚀 Deploying AirEquity AI to Render

This repository is pre-configured for **1-click / zero-config deployment** on [Render](https://render.com/).

---

## 📋 Pre-configured Files Added
- [render.yaml](file:///d:/AI%20project/Air_Pollution_Equity_System/render.yaml): Render Blueprint configuration.
- [Procfile](file:///d:/AI%20project/Air_Pollution_Equity_System/Procfile): Process file for running the Streamlit app.
- [.streamlit/config.toml](file:///d:/AI%20project/Air_Pollution_Equity_System/.streamlit/config.toml): Headless server and production network configurations.
- [.gitignore](file:///d:/AI%20project/Air_Pollution_Equity_System/.gitignore): Excludes cache, build, and virtual environment files.
- [Dockerfile](file:///d:/AI%20project/Air_Pollution_Equity_System/Dockerfile): Ready for container-based deployment if preferred.

---

## 🛠️ Step 1: Push Your Code to GitHub / GitLab

If you haven't already pushed this project to a GitHub repository:

1. Open your terminal or Git Bash.
2. Initialize and commit your project:
   ```bash
   git init
   git add .
   git commit -m "Configure AirEquity AI for Render deployment"
   ```
3. Link to your GitHub repository and push:
   ```bash
   git branch -M main
   git remote add origin https://github.com/<YOUR-USERNAME>/<YOUR-REPO-NAME>.git
   git push -u origin main
   ```

---

## 🌐 Step 2: Deploy on Render

### Option A: Using Render Blueprints (Recommended - Fully Automated)
1. Log in to [Render Dashboard](https://dashboard.render.com/).
2. Click **New +** in the top navigation bar and select **Blueprint**.
3. Connect your GitHub account and select your repository (`Air_Pollution_Equity_System`).
4. Render will automatically detect [render.yaml](file:///d:/AI%20project/Air_Pollution_Equity_System/render.yaml) and configure:
   - **Service Type:** Web Service
   - **Runtime:** Python 3.11.9
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `streamlit run app.py --server.port $PORT --server.address 0.0.0.0 --server.headless true --server.enableCORS false --server.enableXsrfProtection false`
5. Click **Apply**. Render will build and deploy your app.

---

### Option B: Manual Web Service Setup (Step-by-Step UI)
1. Go to [Render Dashboard](https://dashboard.render.com/).
2. Click **New +** → **Web Service**.
3. Select **Build and deploy from a Git repository** and connect your repository.
4. Fill in the following settings:
   - **Name:** `air-pollution-equity-system` (or your preferred name)
   - **Language:** `Python 3`
   - **Branch:** `main`
   - **Region:** Any (e.g., *Oregon (US West)* or *Frankfurt (EU Central)*)
   - **Build Command:**
     ```bash
     pip install -r requirements.txt
     ```
   - **Start Command:**
     ```bash
     streamlit run app.py --server.port $PORT --server.address 0.0.0.0 --server.headless true --server.enableCORS false --server.enableXsrfProtection false
     ```
   - **Instance Type:** `Free`
5. Expand **Advanced** and add the following Environment Variables:
   - `PYTHON_VERSION`: `3.11.9`
   - `STREAMLIT_SERVER_HEADLESS`: `true`
   - `STREAMLIT_SERVER_ENABLE_CORS`: `false`
   - `STREAMLIT_SERVER_ENABLE_XSRF_PROTECTION`: `false`
6. Click **Create Web Service**.

---

## 🔍 Verification & Access
- Once the deployment logs show:
  ```text
  You can now view your Streamlit app in your browser.
  URL: http://0.0.0.0:...
  ```
- Click the live Render URL at the top of the service page (e.g. `https://air-pollution-equity-system.onrender.com`).
- Your interactive AirEquity AI dashboard will be live and publicly accessible!
