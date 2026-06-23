# 🚦 Traffic Command Center — Project Documentation

> **Flipkart Grid 7.0 Hackathon | Round 2**
> Problem Domain: Event-Driven Congestion (Planned & Unplanned)

---

## 📌 Problem Statement

Political rallies, festivals, sports events, construction activities, and sudden gatherings create **localized traffic breakdowns** in Bangalore.

### Why It''s Hard Today
- Event impact is **not quantified** in advance
- Resource deployment is **experience-driven**, not data-driven
- There is **no post-event learning system**

### Our Solution Direction
Use **historical + real-time data** to:
1. **Forecast** event-related traffic impact (severity 1–5)
2. **Recommend** optimal manpower, barricading, and diversion plans
3. **Retrieve** proven mitigation playbooks via RAG (Retrieval-Augmented Generation)

---

## 🏗️ Project Architecture

```
Traffic_Command_Center/
│
├── dashboard.py            ← 🖥️  Streamlit UI (5 pages, premium dark theme)
├── app_engine.py           ← 🤖  XGBoost ML Engine (severity + delay prediction)
├── mitigation_rag.py       ← 📚  TF-IDF RAG playbook retrieval system
├── generate_data.py        ← 🔧  ETL: generates events_historical.csv from raw data
├── server.py               ← 🌐  FastAPI REST backend (optional)
├── requirements.txt        ← 📦  Python dependencies
│
├── data/
│   ├── events_historical.csv              ← 2000+ engineered training rows
│   ├── violation_patterns.csv             ← 5000+ vehicle violation patterns
│   └── Astram event data_anonymized*.csv  ← Real Bangalore traffic dataset (8,173 rows)
│
└── models/
    ├── severity_model.pkl    ← XGBoost severity classifier (auto-generated)
    └── delay_model.pkl       ← XGBoost delay regressor (auto-generated)
```

---

## 🚀 How to Run the Prototype

### Step 1 — Install dependencies
```bash
pip install -r requirements.txt
```

### Step 2 — Generate training data
```bash
python generate_data.py
```
This reads the real Astram dataset and produces `data/events_historical.csv`.

### Step 3 — Train the ML models (optional — auto-trains on first run)
```bash
python app_engine.py
```

### Step 4 — Launch the dashboard
```bash
streamlit run dashboard.py
```
Open **http://localhost:8501** in your browser.

### Step 5 — (Optional) Start the FastAPI backend
```bash
uvicorn server:app --host 0.0.0.0 --port 8000 --reload
```
API docs at **http://localhost:8000/docs**

---

## 🖥️ Dashboard Pages

### 🎯 1. Command Center
- **Live KPI cards**: Total Events, Avg Response Time, Zones Monitored, Prediction Accuracy
- **Recent Events table**: Last 12 events with severity color-coding
- **Severity Distribution donut chart**: Breakdown across 5 severity levels
- **City-wide Congestion Trend**: Monthly event count + avg severity (dual-axis chart)

### 📊 2. Predict & Plan *(Core Feature)*
- Input form: Event type, zone, crowd size, duration, time-of-day, weather, road type, VIP flag
- **AI Severity Gauge**: Predicted severity 1–5 with confidence score
- **Estimated delay**: Category-based delay estimate
- **Resource recommendations**: Personnel, Barricades, Diversions, Estimated Cost (INR)
- **Risk factors**: Dynamic list based on event parameters
- **RAG Advisory**: Full mitigation playbook retrieved for the event type

### 📈 3. Analytics Hub
Three tabs:
- **Distribution**: Avg severity by event type (bar), Events by hour (area chart)
- **Zone Heatmap**: Zone x Event Type severity pivot heatmap
- **Model Info**: XGBoost feature importances, severity histogram

### 🗺️ 4. Zone Intelligence
- **Interactive Folium map** of all 15 Bangalore zones
- Color-coded circles (green to red) based on historical avg severity
- Click any zone for popup with stats
- **Zone Performance Summary** table with risk level labels

### 📚 5. Knowledge Base
- Searchable library of **10 Bangalore-specific event playbooks**
- Each playbook: Scenario, Actions, Barricade Pattern, Diversion, Manpower, Setup Time, Risks
- Events: Political Rally, Cricket Match, Religious Festival, Construction, VIP Movement,
  Protest, Concert, Marathon, Market Fair, Accident

---

## 🤖 ML Pipeline

### Model 1 — Severity Classifier (XGBoost)
- **Target**: congestion_severity (1–5 scale)
- **Features**: Event type, crowd size, duration, time-of-day, weather, road type,
  intersections, VIP flag, zone history, weekday/weekend
- **Evaluation**: Cross-validation accuracy, F1-score, confusion matrix

### Model 2 — Delay Regressor (XGBoost)
- **Target**: actual_delay_minutes
- **Features**: Same as severity model + predicted severity
- **Evaluation**: MAE (Mean Absolute Error)

### Heuristic Fallback
When ML models are not yet trained, the dashboard uses a rule-based scoring engine
with the same feature inputs — fully functional out of the box.

---

## 📚 RAG Knowledge Base

Built using **TF-IDF + Cosine Similarity** (no external APIs required).

```
query → TF-IDF vectorize → cosine similarity → top-k playbook match
```

Each playbook contains:
- title, event_type, scenario
- actions[] — 5 to 8 step-by-step instructions
- barricade_pattern, diversion_strategy
- manpower, setup_time, risk_factors[]

All playbooks are Bangalore-specific (Chinnaswamy, MG Road, ORR, Silk Board, etc.)

---

## 🗃️ Dataset Details

### Real Dataset — Astram Bangalore Traffic
- **8,173 rows** of anonymized Bangalore Traffic Police event records
- Key columns: event_cause, zone_number, location, start_datetime, end_datetime, status

### Engineered Dataset — events_historical.csv
- **2,000+ rows** generated by generate_data.py
- 26 feature columns: event_type, zone, expected_crowd, congestion_severity,
  actual_delay_minutes, manpower_deployed, barricades_used, diversions_created

### Violation Patterns — violation_patterns.csv
- **5,000+ rows** simulating police violation data
- Columns: date, vehicle_type, violation_type, zone, junction_id, time_of_day,
  is_event_day, nearby_event_type

---

## 🔌 API Endpoints (FastAPI — server.py)

| Method | Endpoint                       | Description                        |
|--------|--------------------------------|------------------------------------|
| GET    | /api/health                    | Health check + model status        |
| POST   | /api/predict                   | Full prediction (ML + RAG)         |
| POST   | /api/recommend                 | Resource recommendation only       |
| POST   | /api/rag/advise                | RAG advisory only                  |
| GET    | /api/events                    | List historical events (paginated) |
| GET    | /api/analytics/summary         | Overall analytics                  |
| GET    | /api/analytics/city/{zone}     | Zone-specific analytics            |
| GET    | /api/analytics/event-types     | Stats by event type                |
| POST   | /api/model/retrain             | Trigger model retraining           |
| GET    | /api/model/feature-importance  | Feature importance                 |
| GET    | /api/zones                     | All zones with stats               |

---

## 📦 Dependencies

```
streamlit          — Dashboard UI
xgboost            — ML model training
scikit-learn       — Feature engineering, TF-IDF RAG
pandas             — Data manipulation
numpy              — Numerical operations
plotly             — Interactive charts
folium             — Interactive Bangalore map
streamlit-folium   — Folium inside Streamlit
fastapi            — REST API backend
uvicorn            — ASGI server
pydantic           — Data validation
joblib             — Model serialization
requests           — HTTP client
```

---

## 🔑 Key Innovation Points (for Judges)

| Innovation                  | Description                                                                   |
|-----------------------------|-------------------------------------------------------------------------------|
| Pre-event Quantification    | ML predicts severity BEFORE the event using crowd, time, weather, zone        |
| RAG Playbook Retrieval      | TF-IDF retrieves best-matching operational playbook — no GPT required         |
| Resource Optimization       | Auto-calculates personnel, barricades, diversions, and total cost (INR)       |
| 15 Bangalore Zones          | Real geographic zones with historical congestion baselines                    |
| Dual-mode Dashboard         | Works standalone (no server) or with FastAPI backend                          |
| Real Data Integration       | Trained on actual Astram Bangalore traffic dataset (8,173 events)             |

---

## 👥 Bangalore Zones Covered

| Zone            | Coordinates          | Notes                          |
|-----------------|----------------------|--------------------------------|
| Madiwala        | 12.9226, 77.6174     | High violation density         |
| Shivajinagar    | 12.9857, 77.6057     | Central zone, rally-prone      |
| HSR Layout      | 12.9116, 77.6389     | IT corridor                    |
| Cubbon Park     | 12.9763, 77.5929     | Chinnaswamy stadium vicinity   |
| K.R. Pura       | 13.0074, 77.6869     | Eastern corridor               |
| Bellandur       | 12.9256, 77.6762     | IT hub, peak-hour congestion   |
| Vijayanagar     | 12.9711, 77.5331     | Western residential zone       |
| Upparpet        | 12.9672, 77.5773     | Commercial, market-heavy       |
| Whitefield      | 12.9698, 77.7500     | IT park zone                   |
| Koramangala     | 12.9352, 77.6245     | High-density mixed use         |
| Indiranagar     | 12.9784, 77.6408     | Entertainment district         |
| Jayanagar       | 12.9308, 77.5838     | Residential, festival-prone    |
| Marathahalli    | 12.9591, 77.6974     | Outer Ring Road junction       |
| Electronic City | 12.8399, 77.6771     | Tech park corridor             |
| Hebbal          | 13.0358, 77.5970     | Northern flyover zone          |

---

## ✅ Current Component Status

| Component                     | Status                                |
|-------------------------------|---------------------------------------|
| dashboard.py — UI             | ✅ Running on http://localhost:8501   |
| generate_data.py — ETL        | ✅ Generates 2000+ rows               |
| app_engine.py — ML Engine     | ✅ XGBoost classifier + regressor     |
| mitigation_rag.py — RAG       | ✅ TF-IDF playbook retrieval          |
| server.py — FastAPI           | ✅ Available (optional)               |
| Sidebar navigation            | ✅ All 5 pages working                |
| Data loading (auto-detect)    | ✅ Handles both CSV formats           |
| Heuristic fallback            | ✅ Works without trained models       |
| Bangalore zone map (Folium)   | ✅ Color-coded circle markers         |
| Predict & Plan page           | ✅ Full form + severity gauge + RAG   |
| Analytics Hub                 | ✅ 3 sub-tabs with interactive charts |
| Knowledge Base search         | ✅ Search across all 10 playbooks     |

---

*Built for Flipkart Grid 7.0 · Event-Driven Congestion Track · Bangalore AI Traffic Platform*
