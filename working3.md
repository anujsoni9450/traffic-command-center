# Flipkart Grid 7.0 - Prototype Round 2 Submission

## Title
Traffic Command Center: AI-Powered Event-Driven Congestion Intelligence

## Description
**Problem Statement**
Urban traffic congestion in Bangalore is heavily influenced by dynamic events such as VIP movements, cricket matches, and religious festivals. These events cause sudden, unpredictable gridlocks that traditional traffic management systems fail to anticipate or mitigate effectively.

**Our Solution**
The Traffic Command Center is a premium, AI-powered intelligence platform built for the Bangalore Traffic Police. It proactively predicts the severity of congestion caused by upcoming events and automatically recommends resource deployments and mitigation strategies to prevent gridlock before it happens.

**Key Features**
* **Event Impact Predictor:** Uses an XGBoost Machine Learning model trained on historical Bangalore traffic violation and event data to predict congestion severity (1-5 scale) and estimated delays.
* **Smart Resource Allocation:** Automatically calculates the required manpower, barricades, and traffic diversions based on crowd size, zone layout, and predicted severity.
* **AI Mitigation Advisory (RAG):** A Retrieval-Augmented Generation (RAG) knowledge base that instantly surfaces detailed, Bangalore-specific playbooks (e.g., managing IPL crowds at Chinnaswamy or VIP movements along Old Airport Road).
* **Command Center Dashboard:** A premium, dark-mode Streamlit interface providing real-time analytics, zone intelligence mapping, and historical congestion trends.

**Tech Stack**
* **Frontend/Backend:** Streamlit, Python
* **Machine Learning:** XGBoost, Scikit-learn, Pandas
* **Knowledge Base (RAG):** TF-IDF, Cosine Similarity
* **Visualizations:** Plotly, Folium (Interactive Maps)

## Theme
Smart City / Smart Mobility / Traffic Management

## Instructions to Run
1. Ensure Python 3.10+ is installed on your system.
2. Extract the provided ZIP file and open the directory in your terminal.
3. Install the required dependencies by running:
   `pip install -r requirements.txt`
4. Start the Traffic Command Center dashboard by running:
   `streamlit run dashboard.py`
5. The dashboard will automatically open in your web browser at http://localhost:8501.
   *(Note: The ML models will automatically train on the first run, which takes ~5 seconds).*

## Important Links & Files
- **Source Code Zip:** `Traffic_Command_Center_SourceCode.zip` (Attached in submission)
- **Video Demo:** [Insert YouTube/Drive Link Here]
- **Presentation:** [Upload Pitch Deck PDF/PPTX]
