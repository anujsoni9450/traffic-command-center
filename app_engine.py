import pandas as pd
import numpy as np
from xgboost import XGBClassifier, XGBRegressor
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
import os
import joblib

class TrafficMLEngine:
    def __init__(self):
        self.model_dir = 'models'
        os.makedirs(self.model_dir, exist_ok=True)
        self.severity_model_path = os.path.join(self.model_dir, 'severity_model.pkl')
        self.delay_model_path = os.path.join(self.model_dir, 'delay_model.pkl')
        self.encoders_path = os.path.join(self.model_dir, 'encoders.pkl')
        
        self.severity_model = None
        self.delay_model = None
        self.encoders = {}
        self.categorical_cols = ['event_type', 'zone', 'weather_condition', 'time_of_day', 'road_type']
        
        self.is_trained_flag = False

    def is_trained(self):
        return self.is_trained_flag or os.path.exists(self.severity_model_path)

    def load_data(self):
        data_path = 'data/events_historical.csv'
        if not os.path.exists(data_path):
            print(f"Data not found at {data_path}, please run generate_data.py")
            return None
        return pd.read_csv(data_path)

    def train_all(self):
        df = self.load_data()
        if df is None: return False
        
        print("Training models...")
        # Simple feature engineering for hackathon
        X = df[self.categorical_cols + ['expected_crowd', 'duration_hours', 'is_weekend', 'is_holiday', 'nearby_intersections', 'num_entry_exit_points', 'is_vip_route']].copy()
        
        for col in self.categorical_cols:
            le = LabelEncoder()
            X[col] = le.fit_transform(X[col].astype(str))
            self.encoders[col] = le
            
        y_severity = df['congestion_severity']
        # For XGBoost multi-class, labels must start from 0
        y_severity_encoded = y_severity - 1 
        
        y_delay = df['actual_delay_minutes']

        self.severity_model = XGBClassifier(random_state=42)
        self.severity_model.fit(X, y_severity_encoded)
        
        self.delay_model = XGBRegressor(random_state=42)
        self.delay_model.fit(X, y_delay)

        joblib.dump(self.severity_model, self.severity_model_path)
        joblib.dump(self.delay_model, self.delay_model_path)
        joblib.dump(self.encoders, self.encoders_path)
        self.is_trained_flag = True
        print("Models trained and saved.")
        return True

    def load_models(self):
        if os.path.exists(self.severity_model_path):
            self.severity_model = joblib.load(self.severity_model_path)
            self.delay_model = joblib.load(self.delay_model_path)
            self.encoders = joblib.load(self.encoders_path)
            self.is_trained_flag = True
            
    def predict(self, event_dict):
        if not self.is_trained():
            self.train_all()
            
        # Convert single dict to DataFrame
        df = pd.DataFrame([event_dict])
        
        # Prepare features
        X = df.copy()
        missing_cols = []
        for col in self.categorical_cols:
            if col in X.columns:
                try:
                    X[col] = self.encoders[col].transform(X[col].astype(str))
                except ValueError:
                    # Handle unseen labels gracefully
                    X[col] = 0
            else:
                 missing_cols.append(col)
                 
        if missing_cols:
            # Fallback if critical data is missing
             print("Missing columns for prediction:", missing_cols)
             return {"severity": 3, "estimated_delay": 30}

        features = self.categorical_cols + ['expected_crowd', 'duration_hours', 'is_weekend', 'is_holiday', 'nearby_intersections', 'num_entry_exit_points', 'is_vip_route']
        
        # Fill missing numeric features with defaults
        for f in features:
            if f not in X.columns:
                X[f] = 0
                
        X = X[features]
        
        # Predict
        severity_pred = self.severity_model.predict(X)[0] + 1 # Convert back to 1-5
        
        # Get probability/confidence
        probs = self.severity_model.predict_proba(X)[0]
        confidence = float(np.max(probs) * 100)
        
        delay_pred = float(self.delay_model.predict(X)[0])
        
        return {
            "severity": int(severity_pred),
            "estimated_delay": max(0, int(delay_pred)),
            "confidence": round(confidence, 1)
        }
        
    def get_feature_importance(self):
        if not self.is_trained():
            return {}
        importance = self.severity_model.feature_importances_
        features = self.categorical_cols + ['expected_crowd', 'duration_hours', 'is_weekend', 'is_holiday', 'nearby_intersections', 'num_entry_exit_points', 'is_vip_route']
        return dict(zip(features, [float(i) for i in importance]))
