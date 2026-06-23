# 🚀 Deploy Traffic Command Center — Free Public URL

## Option 1: Streamlit Community Cloud (RECOMMENDED — Free, Permanent URL)
> Best for hackathons. Gets you a link like: `https://traffic-cmd-center.streamlit.app`

### Step 1 — Create GitHub Repository
1. Go to https://github.com/new
2. Repository name: `traffic-command-center`
3. Set to **Public**
4. Click **Create repository**

### Step 2 — Upload Your Code
Open PowerShell in `C:\Users\DELL\Desktop\New folder (2)\Traffic_Command_Center` and run:
```bash
git init
git add .
git commit -m "Initial commit: Traffic Command Center - Flipkart Grid 7.0"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/traffic-command-center.git
git push -u origin main
```

### Step 3 — Deploy on Streamlit Cloud
1. Go to https://share.streamlit.io
2. Sign in with GitHub
3. Click **New app**
4. Select your repository: `traffic-command-center`
5. Branch: `main`
6. Main file path: `dashboard.py`
7. Click **Deploy!**

✅ Your app will be live at: `https://traffic-command-center.streamlit.app`

---

## Option 2: Render (Free Tier — needs a render.yaml)

### render.yaml (create this file in your project root):
```yaml
services:
  - type: web
    name: traffic-command-center
    env: python
    buildCommand: pip install -r requirements.txt && python generate_data.py && python app_engine.py
    startCommand: streamlit run dashboard.py --server.port $PORT --server.address 0.0.0.0
    plan: free
```

1. Push code to GitHub (same as above)
2. Go to https://render.com → New → Web Service
3. Connect your GitHub repo
4. It will auto-detect `render.yaml`
5. Click **Deploy**

---

## Important: requirements.txt for Cloud Deployment
Make sure your requirements.txt has these exact versions (cloud-safe):
```
streamlit>=1.28.0
xgboost>=2.0.0
scikit-learn>=1.3.0
pandas>=2.0.0
numpy>=1.24.0
plotly>=5.15.0
folium>=0.14.0
streamlit-folium>=0.13.0
fastapi>=0.100.0
uvicorn>=0.23.0
pydantic>=2.0.0
joblib>=1.3.0
requests>=2.31.0
```

---

## For the Hackathon Submission Form
- **Demo Link**: Paste your Streamlit Cloud URL here
- **Repository URL**: Paste your GitHub URL here
