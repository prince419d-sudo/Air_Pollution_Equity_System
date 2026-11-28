# Cloud Deployment Guide — AirEquity AI

This document provides production and cloud deployment specifications for the **Weather-Aware Air-Pollution Exposure Equity Analysis System**.

---

## 1. Supported Deployment Targets

| Platform | Deployment Type | Recommended Build Environment |
| :--- | :--- | :--- |
| **Streamlit Community Cloud** | Native Git-linked repository | Python 3.10 / 3.11 |
| **Render** | Web Service (Native Python or Docker) | Python 3.11 / Docker |
| **Hugging Face Spaces** | Streamlit Space | Python 3.10 / 3.11 |
| **Railway / Fly.io / AWS ECS** | Docker Container | Docker (`Dockerfile` included) |

---

## 2. Option A: Streamlit Community Cloud (Recommended & Free)

1. **Push to GitHub**:
   Ensure all changes are pushed to your remote repository on GitHub:
   ```bash
   git add .
   git commit -m "Production release: multi-view environmental intelligence platform"
   git push origin main
   ```

2. **Connect to Streamlit Cloud**:
   - Navigate to [share.streamlit.io](https://share.streamlit.io/).
   - Click **"New app"**.
   - Select your GitHub repository (`Air_Pollution_Equity_System`), branch (`main`), and set **Main file path** to:
     ```text
     app.py
     ```

3. **Advanced Settings**:
   - Python Version: **3.11** (recommended).
   - No external secret credentials or environment variables are required.

4. **Deploy**:
   - Click **"Deploy!"**.
   - The platform will automatically install dependencies from `requirements.txt` and launch the application.

---

## 3. Option B: Render Web Service

1. **Deploy with Native Python**:
   - Create a **New Web Service** connected to your repository.
   - **Environment**: `Python 3`
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command** (or rely on `Procfile`):
     ```bash
     streamlit run app.py --server.port $PORT --server.address 0.0.0.0 --server.headless true --server.enableCORS false --server.enableXsrfProtection false
     ```

2. **Deploy with Docker**:
   - The repository includes a pre-configured `Dockerfile` with health checks.
   - Select **Docker** environment on Render; it will build and expose port `8501`.

---

## 4. Option C: Local / Server Docker Container

Build and run the standalone container locally or on an EC2 / VPS instance:

```bash
# Build Docker image
docker build -t airequity-ai:latest .

# Run container
docker run -d -p 8501:8501 --name airequity-container airequity-ai:latest

# Open in browser
# http://localhost:8501
```

---

## 5. Pre-Flight Checklist & Troubleshooting

- **Dataset & Model Assets**: Serialized models (`models/best_model.pkl`, `models/preprocessor.pkl`) and regional dataset records (`data/processed/cleaned_data.csv`) are tracked in the repository and loaded dynamically via `pathlib.Path(__file__).resolve().parent`.
- **Plotly Maps**: Configured with MapLibre `go.Scattermap` using `carto-positron` and `open-street-map`, requiring no proprietary Mapbox tokens.
- **Viewing Logs**:
  - In Streamlit Cloud: Click **"Manage app"** in the bottom-right corner and open the **Logs** tab.
  - In Render / Docker: Inspect console output via `docker logs airequity-container` or the Render deployment console.
