"""
generate_data.py
=================
Reads the real Astram (Bangalore Traffic) event dataset and:
1. Engineers features needed by the ML engine (congestion_severity, crowd proxies, etc.)
2. Saves a clean events_historical.csv that app_engine.py can train on.

Also generates violation_patterns.csv (synthetic) for supporting visualisations.

Run:
    python generate_data.py
"""

import pandas as pd
import numpy as np
import os
from datetime import datetime

REAL_DATA_FILE = "data/Astram event data_anonymized - Astram event data_anonymizedb40ac87.csv"
OUTPUT_EVENTS  = "data/events_historical.csv"
OUTPUT_VIOL    = "data/violation_patterns.csv"

np.random.seed(42)

# ── 1. ZONE MAPPING (real dataset zones → friendly Bangalore names) ──────────
ZONE_MAP = {
    "Central Zone 1": "Cubbon Park",
    "Central Zone 2": "Shivajinagar",
    "North Zone 1":   "Hebbal",
    "North Zone 2":   "K.R. Pura",
    "South Zone 1":   "Jayanagar",
    "South Zone 2":   "Electronic City",
    "East Zone 1":    "Whitefield",
    "East Zone 2":    "Marathahalli",
    "West Zone 1":    "Vijayanagar",
    "West Zone 2":    "Indiranagar",
}

# ── 2. CAUSE → EVENT-TYPE MAPPING ────────────────────────────────────────────
CAUSE_TO_EVENT = {
    "vehicle_breakdown": "Accident",
    "accident":          "Accident",
    "public_event":      "Concert",
    "procession":        "Religious Festival",
    "vip_movement":      "VIP Movement",
    "protest":           "Protest",
    "construction":      "Construction",
    "pot_holes":         "Construction",
    "road_conditions":   "Construction",
    "water_logging":     "Construction",
    "congestion":        "Market Fair",
    "tree_fall":         "Accident",
    "others":            "Market Fair",
    "Debris":            "Construction",
    "test_demo":         "Market Fair",
}

# ── 3. SEVERITY DERIVATION RULES ─────────────────────────────────────────────
def derive_severity(row) -> int:
    """Deterministic severity 1-5 from real data fields."""
    score = 0

    # Priority
    if str(row.get("priority", "Low")) == "High":
        score += 2

    # Road closure
    if str(row.get("requires_road_closure", "False")).lower() in ("true", "1", "yes"):
        score += 2

    # Event type (planned = more organised = lower severity)
    if str(row.get("event_type", "unplanned")) == "unplanned":
        score += 1

    # Cause
    cause = str(row.get("event_cause", "others"))
    high_impact = {"accident", "vip_movement", "protest", "procession", "public_event"}
    med_impact  = {"construction", "water_logging", "congestion"}
    if cause in high_impact:
        score += 2
    elif cause in med_impact:
        score += 1

    # Duration (in hours, if available)
    try:
        start = pd.to_datetime(row["start_datetime"], errors="coerce")
        end   = pd.to_datetime(row["closed_datetime"], errors="coerce")
        if pd.notna(start) and pd.notna(end):
            hours = (end - start).total_seconds() / 3600
            if hours > 4:
                score += 1
    except Exception:
        pass

    severity = max(1, min(5, score))
    return severity


# ── 4. RESOURCE DERIVATION ────────────────────────────────────────────────────
def derive_resources(severity: int, crowd: int) -> dict:
    manpower   = int((crowd / 200) * severity + 10)
    barricades = int(severity * 8 + crowd / 500)
    diversions = min(15, severity * 2)
    delay      = int(severity * 12 + np.random.randint(5, 20))
    return dict(manpower_deployed=manpower, barricades_used=barricades,
                diversions_created=diversions, actual_delay_minutes=delay)


# ── 5. MAIN PROCESSING ───────────────────────────────────────────────────────
def main():
    os.makedirs("data", exist_ok=True)
    os.makedirs("models", exist_ok=True)

    print("=" * 60)
    print("  Traffic Command Center — Data Preparation")
    print("=" * 60)

    # ── 5a. Load real Astram data ─────────────────────────────────────────────
    if not os.path.exists(REAL_DATA_FILE):
        print(f"[WARN] Real data not found at {REAL_DATA_FILE}")
        print("[INFO] Generating fully synthetic dataset instead …")
        df_real = None
    else:
        df_real = pd.read_csv(REAL_DATA_FILE, low_memory=False)
        print(f"[OK]  Loaded real data: {len(df_real):,} rows")

    if df_real is not None:
        # ── Map real data columns → our schema ───────────────────────────────
        df_real["zone_mapped"]   = df_real["zone"].map(ZONE_MAP).fillna("Upparpet")
        df_real["event_type_ml"] = df_real["event_cause"].map(CAUSE_TO_EVENT).fillna("Market Fair")
        df_real["congestion_severity"] = df_real.apply(derive_severity, axis=1)

        # Parse dates
        df_real["start_dt"] = pd.to_datetime(df_real["start_datetime"], errors="coerce")
        df_real["date"]      = df_real["start_dt"].dt.date
        df_real["day_of_week"]= df_real["start_dt"].dt.dayofweek
        df_real["month"]     = df_real["start_dt"].dt.month
        df_real["is_weekend"] = df_real["day_of_week"].isin([5, 6]).astype(int)
        df_real["hour"]      = df_real["start_dt"].dt.hour

        def hour_to_tod(h):
            if   6 <= h < 10: return "Morning Rush"
            elif 10 <= h < 16: return "Midday"
            elif 16 <= h < 20: return "Evening Rush"
            elif 20 <= h < 24: return "Night"
            else:              return "Late Night"

        df_real["time_of_day"] = df_real["hour"].apply(hour_to_tod)

        # Proxy features
        road_types   = ["Arterial", "Sub-arterial", "National Highway", "State Highway", "Local", "Service Road"]
        weather_opts = ["Clear", "Rainy", "Overcast", "Foggy"]
        n = len(df_real)

        df_real["expected_crowd"]           = df_real["congestion_severity"] * np.random.randint(3000, 8000, size=n) + 500
        df_real["duration_hours"]           = np.clip(np.random.exponential(2.5, n), 0.5, 24)
        df_real["is_holiday"]               = np.random.choice([0, 1], n, p=[0.9, 0.1])
        df_real["road_type"]                = np.random.choice(road_types, n)
        df_real["weather_condition"]        = np.random.choice(weather_opts, n, p=[0.55, 0.20, 0.15, 0.10])
        df_real["nearby_intersections"]     = df_real["congestion_severity"] + np.random.randint(1, 6, n)
        df_real["num_entry_exit_points"]    = np.random.randint(1, 9, n)
        df_real["historical_avg_speed_kmph"]= 60 - df_real["congestion_severity"] * 8 + np.random.randint(-5, 5, n)
        df_real["is_vip_route"]             = (df_real["event_cause"] == "vip_movement").astype(int)
        df_real["nearby_violations_count"]  = df_real["congestion_severity"] * np.random.randint(5, 25, size=n)
        df_real["success_score"]            = 10 - df_real["congestion_severity"] + np.random.randint(0, 2, n)
        df_real["city"]                     = "Bangalore"

        # Derive resource columns
        resources = df_real.apply(
            lambda r: derive_resources(r["congestion_severity"], r["expected_crowd"]), axis=1
        )
        resource_df = pd.DataFrame(resources.tolist())
        df_real = pd.concat([df_real.reset_index(drop=True), resource_df], axis=1)

        # Final schema
        out_cols = {
            "id": "event_id",
            "description": "event_name",
            "event_type_ml": "event_type",
            "city": "city",
            "zone_mapped": "zone",
            "expected_crowd": "expected_crowd",
            "duration_hours": "duration_hours",
            "date": "date",
            "day_of_week": "day_of_week",
            "month": "month",
            "is_weekend": "is_weekend",
            "is_holiday": "is_holiday",
            "road_type": "road_type",
            "nearby_intersections": "nearby_intersections",
            "num_entry_exit_points": "num_entry_exit_points",
            "historical_avg_speed_kmph": "historical_avg_speed_kmph",
            "weather_condition": "weather_condition",
            "time_of_day": "time_of_day",
            "is_vip_route": "is_vip_route",
            "nearby_violations_count": "nearby_violations_count",
            "congestion_severity": "congestion_severity",
            "actual_delay_minutes": "actual_delay_minutes",
            "manpower_deployed": "manpower_deployed",
            "barricades_used": "barricades_used",
            "diversions_created": "diversions_created",
            "success_score": "success_score",
        }
        df_out = df_real[[c for c in out_cols if c in df_real.columns]].rename(columns=out_cols)
        df_out["event_name"] = df_out.get("event_name", pd.Series(["Event"] * len(df_out))).fillna("Bangalore Traffic Event")

    else:
        # ── Fully synthetic fallback ─────────────────────────────────────────
        ZONES = list(ZONE_MAP.values()) + ["Madiwala", "HSR Layout", "Bellandur", "Koramangala", "Jayanagar"]
        EVENT_TYPES = list(CAUSE_TO_EVENT.values())
        WEATHER = ["Clear", "Rainy", "Overcast", "Foggy"]
        ROAD_TYPES = ["Arterial", "Sub-arterial", "National Highway", "State Highway", "Local"]
        TIMES = ["Morning Rush", "Midday", "Evening Rush", "Night", "Late Night"]

        N = 2200
        event_types = np.random.choice(EVENT_TYPES, N)
        zones       = np.random.choice(ZONES, N)
        crowd       = np.random.randint(500, 200000, N)
        severity    = np.clip(
            (crowd // 30000) + np.random.randint(1, 3, N), 1, 5
        ).astype(int)

        resources_list = [derive_resources(int(s), int(c)) for s, c in zip(severity, crowd)]
        res_df = pd.DataFrame(resources_list)

        df_out = pd.DataFrame({
            "event_id": [f"EVT{i:04d}" for i in range(N)],
            "event_name": [f"Event {i}" for i in range(N)],
            "event_type": event_types,
            "city": "Bangalore",
            "zone": zones,
            "expected_crowd": crowd,
            "duration_hours": np.clip(np.random.exponential(3, N), 0.5, 24),
            "date": pd.date_range("2023-01-01", periods=N, freq="8h").date,
            "day_of_week": np.random.randint(0, 7, N),
            "month": np.random.randint(1, 13, N),
            "is_weekend": np.random.choice([0, 1], N, p=[0.7, 0.3]),
            "is_holiday": np.random.choice([0, 1], N, p=[0.9, 0.1]),
            "road_type": np.random.choice(ROAD_TYPES, N),
            "nearby_intersections": np.random.randint(1, 15, N),
            "num_entry_exit_points": np.random.randint(1, 9, N),
            "historical_avg_speed_kmph": np.random.randint(8, 55, N),
            "weather_condition": np.random.choice(WEATHER, N, p=[0.55, 0.2, 0.15, 0.1]),
            "time_of_day": np.random.choice(TIMES, N),
            "is_vip_route": np.random.choice([0, 1], N, p=[0.85, 0.15]),
            "nearby_violations_count": severity * np.random.randint(5, 25, N),
            "congestion_severity": severity,
        })
        df_out = pd.concat([df_out, res_df], axis=1)

    df_out.to_csv(OUTPUT_EVENTS, index=False)

    # ── 6. Summary stats ─────────────────────────────────────────────────────
    print(f"\nEvents dataset : {OUTPUT_EVENTS}")
    print(f"  Rows         : {len(df_out):,}")
    print(f"  Columns      : {len(df_out.columns)}")
    sv = df_out["congestion_severity"].value_counts().sort_index()
    print("\n  Severity distribution:")
    labels = {1: "Minimal", 2: "Low", 3: "Moderate", 4: "High", 5: "Gridlock"}
    for lvl, cnt in sv.items():
        bar = "#" * (cnt // 20)
        print(f"    {int(lvl)} ({labels.get(int(lvl), '?'):>8}) : {cnt:4d}  {bar}")

    # ── 7. Violation patterns (synthetic) ────────────────────────────────────
    N_VIO = 5500
    viol_zones = list(ZONE_MAP.values()) if df_real is None else list(df_real["zone_mapped"].dropna().unique())
    viol_df = pd.DataFrame({
        "date": pd.date_range("2023-01-01", periods=N_VIO, freq="1h").date,
        "vehicle_type": np.random.choice(["CAR", "SCOOTER", "TANKER", "BUS", "AUTO"], N_VIO,
                                          p=[0.4, 0.35, 0.05, 0.1, 0.1]),
        "violation_type": np.random.choice(["WRONG_SIDE", "NO_PARKING", "SIGNAL_JUMP", "SPEEDING"], N_VIO,
                                            p=[0.3, 0.4, 0.2, 0.1]),
        "zone": np.random.choice(viol_zones if viol_zones else ["Shivajinagar"], N_VIO),
        "junction_id": ["BTP" + str(np.random.randint(1, 200)).zfill(3) for _ in range(N_VIO)],
        "time_of_day": np.random.choice(["Morning Rush", "Midday", "Evening Rush", "Night"], N_VIO),
        "is_event_day": np.random.choice([0, 1], N_VIO, p=[0.875, 0.125]),
        "nearby_event_type": np.random.choice(
            ["Political Rally", "Cricket Match", "Religious Festival", "Construction", "None"], N_VIO,
            p=[0.1, 0.1, 0.15, 0.2, 0.45]
        ),
    })
    viol_df.to_csv(OUTPUT_VIOL, index=False)
    print(f"\nViolations dataset : {OUTPUT_VIOL}")
    print(f"  Rows             : {N_VIO:,}")
    print(f"  Event-day ratio  : {viol_df['is_event_day'].mean()*100:.1f}%")
    print("=" * 60)
    print("  Data generation complete! Run: streamlit run dashboard.py")
    print("=" * 60)


if __name__ == "__main__":
    main()
