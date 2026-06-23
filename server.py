"""
Traffic Command Center — FastAPI Backend Server
================================================
Flipkart Hackathon Prototype

Provides REST API endpoints for:
- ML-based traffic severity prediction
- Resource recommendation for event management
- RAG-powered mitigation advisory
- Historical event analytics and zone-level insights
- Model retraining and feature-importance introspection

Depends on:
    app_engine.TrafficMLEngine   – ML prediction & training pipeline
    mitigation_rag.MitigationRAG – Retrieval-Augmented Generation advisory
"""

from __future__ import annotations

import logging
import math
import sys
from contextlib import asynccontextmanager
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

import numpy as np
import pandas as pd
import uvicorn
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

# ---------------------------------------------------------------------------
# Logging
# ---------------------------------------------------------------------------
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger("traffic_command_center")

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------
PROJECT_DIR = Path(__file__).resolve().parent
DATA_DIR = PROJECT_DIR / "data"
MODEL_DIR = PROJECT_DIR / "models"
HISTORICAL_DATA_PATH = DATA_DIR / "historical_events.csv"

# Severity label mapping used across the application
SEVERITY_LABELS: Dict[int, str] = {
    1: "Low",
    2: "Moderate",
    3: "High",
    4: "Very High",
    5: "Critical",
}

# Default resource recommendations keyed by severity level
DEFAULT_RESOURCE_MAP: Dict[int, Dict[str, Any]] = {
    1: {
        "traffic_personnel": 2,
        "barricades": 4,
        "signal_overrides": 0,
        "ambulances": 0,
        "tow_trucks": 0,
        "cctv_units": 1,
        "diversion_signs": 2,
    },
    2: {
        "traffic_personnel": 5,
        "barricades": 10,
        "signal_overrides": 1,
        "ambulances": 1,
        "tow_trucks": 1,
        "cctv_units": 2,
        "diversion_signs": 4,
    },
    3: {
        "traffic_personnel": 10,
        "barricades": 20,
        "signal_overrides": 3,
        "ambulances": 2,
        "tow_trucks": 2,
        "cctv_units": 4,
        "diversion_signs": 8,
    },
    4: {
        "traffic_personnel": 18,
        "barricades": 30,
        "signal_overrides": 5,
        "ambulances": 3,
        "tow_trucks": 3,
        "cctv_units": 6,
        "diversion_signs": 12,
    },
    5: {
        "traffic_personnel": 25,
        "barricades": 50,
        "signal_overrides": 8,
        "ambulances": 5,
        "tow_trucks": 4,
        "cctv_units": 10,
        "diversion_signs": 20,
    },
}


# ╔══════════════════════════════════════════════════════════════════════════╗
# ║  Pydantic Models                                                        ║
# ╚══════════════════════════════════════════════════════════════════════════╝

class EventInput(BaseModel):
    """Input schema describing an upcoming or ongoing traffic event."""

    event_name: str = Field(..., min_length=1, description="Name/title of the event")
    event_type: str = Field(
        ...,
        description="Category: e.g. 'concert', 'marathon', 'protest', 'festival', 'construction', 'vip_movement'",
    )
    zone: str = Field(..., description="City zone / locality where the event occurs")
    expected_crowd: int = Field(..., ge=0, description="Estimated crowd size")
    duration_hours: float = Field(..., gt=0, description="Expected duration in hours")
    date: str = Field(
        ...,
        description="Event date in YYYY-MM-DD format",
        pattern=r"^\d{4}-\d{2}-\d{2}$",
    )
    road_type: str = Field(
        ...,
        description="Road classification: 'arterial', 'collector', 'local', 'highway'",
    )
    nearby_intersections: int = Field(
        ..., ge=0, description="Number of major intersections within the impact radius"
    )
    num_entry_exit_points: int = Field(
        ..., ge=1, description="Number of entry/exit points available"
    )
    weather_condition: str = Field(
        ...,
        description="Weather: 'clear', 'rain', 'fog', 'storm', 'heatwave'",
    )
    time_of_day: str = Field(
        ...,
        description="Time slot: 'morning', 'afternoon', 'evening', 'night'",
    )
    is_vip_route: bool = Field(
        default=False, description="Whether a VIP route is involved"
    )
    historical_avg_speed_kmph: float = Field(
        ..., gt=0, description="Historical average traffic speed in km/h for this zone"
    )

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "event_name": "Lalbagh Flower Show",
                    "event_type": "festival",
                    "zone": "Lalbagh",
                    "expected_crowd": 50000,
                    "duration_hours": 8.0,
                    "date": "2026-08-15",
                    "road_type": "arterial",
                    "nearby_intersections": 6,
                    "num_entry_exit_points": 4,
                    "weather_condition": "clear",
                    "time_of_day": "morning",
                    "is_vip_route": False,
                    "historical_avg_speed_kmph": 22.5,
                }
            ]
        }
    }


class PredictionResponse(BaseModel):
    """Prediction output including severity, resources, and RAG advisory."""

    severity: int = Field(..., ge=1, le=5, description="Predicted severity (1–5)")
    severity_label: str = Field(..., description="Human-readable severity label")
    confidence: float = Field(
        ..., ge=0.0, le=1.0, description="Model confidence score"
    )
    estimated_delay_min: float = Field(
        ..., ge=0.0, description="Estimated traffic delay in minutes"
    )
    risk_factors: List[str] = Field(
        default_factory=list, description="Identified risk factors"
    )
    recommended_resources: Dict[str, Any] = Field(
        default_factory=dict, description="Resource allocation recommendation"
    )
    rag_advisory: str = Field(
        default="", description="RAG-generated mitigation advisory"
    )


class AnalyticsResponse(BaseModel):
    """Aggregated analytics summary."""

    total_events: int = Field(..., description="Total number of events")
    avg_severity: float = Field(..., description="Average severity score")
    severity_distribution: Dict[str, int] = Field(
        default_factory=dict, description="Count of events per severity label"
    )
    top_zones: List[Dict[str, Any]] = Field(
        default_factory=list, description="Zones ranked by event count"
    )
    event_type_stats: List[Dict[str, Any]] = Field(
        default_factory=list, description="Statistics per event type"
    )


class ResourceRequest(BaseModel):
    """Standalone resource recommendation request."""

    severity: int = Field(..., ge=1, le=5)
    expected_crowd: int = Field(..., ge=0)
    duration_hours: float = Field(..., gt=0)
    road_type: str = Field(default="arterial")
    is_vip_route: bool = Field(default=False)


class RAGRequest(BaseModel):
    """Standalone RAG advisory request."""

    event_type: str
    zone: str
    severity: int = Field(..., ge=1, le=5)
    expected_crowd: int = Field(..., ge=0)
    weather_condition: str = Field(default="clear")
    time_of_day: str = Field(default="morning")


class RetrainResponse(BaseModel):
    """Model retraining result."""

    status: str
    message: str
    metrics: Optional[Dict[str, Any]] = None
    timestamp: str


class HealthResponse(BaseModel):
    """Health-check payload."""

    status: str
    model_loaded: bool
    rag_loaded: bool
    data_loaded: bool
    total_events: int
    timestamp: str


# ╔══════════════════════════════════════════════════════════════════════════╗
# ║  Application State                                                       ║
# ╚══════════════════════════════════════════════════════════════════════════╝

class AppState:
    """Mutable singleton holding runtime objects (model, RAG, data)."""

    def __init__(self) -> None:
        self.ml_engine: Any = None
        self.rag_system: Any = None
        self.historical_df: Optional[pd.DataFrame] = None
        self.model_loaded: bool = False
        self.rag_loaded: bool = False
        self.data_loaded: bool = False


state = AppState()


# ╔══════════════════════════════════════════════════════════════════════════╗
# ║  Helper Functions                                                        ║
# ╚══════════════════════════════════════════════════════════════════════════╝

def _load_historical_data() -> Optional[pd.DataFrame]:
    """Load historical event CSV if it exists."""
    if HISTORICAL_DATA_PATH.exists():
        try:
            df = pd.read_csv(HISTORICAL_DATA_PATH)
            logger.info("Loaded %d historical events from %s", len(df), HISTORICAL_DATA_PATH)
            return df
        except Exception as exc:
            logger.warning("Failed to load historical data: %s", exc)
    else:
        logger.info("No historical data found at %s — starting fresh.", HISTORICAL_DATA_PATH)
    return None


def _build_feature_dict(event: EventInput) -> Dict[str, Any]:
    """Convert an *EventInput* to the flat feature dict expected by the ML engine."""
    return {
        "event_type": event.event_type,
        "zone": event.zone,
        "expected_crowd": event.expected_crowd,
        "duration_hours": event.duration_hours,
        "road_type": event.road_type,
        "nearby_intersections": event.nearby_intersections,
        "num_entry_exit_points": event.num_entry_exit_points,
        "weather_condition": event.weather_condition,
        "time_of_day": event.time_of_day,
        "is_vip_route": int(event.is_vip_route),
        "historical_avg_speed_kmph": event.historical_avg_speed_kmph,
    }


def _identify_risk_factors(event: EventInput) -> List[str]:
    """Heuristic risk-factor identification based on event attributes."""
    risks: List[str] = []
    if event.expected_crowd > 25_000:
        risks.append("Very large crowd expected (>25 000)")
    if event.duration_hours > 6:
        risks.append(f"Long event duration ({event.duration_hours}h)")
    if event.weather_condition in ("rain", "storm", "fog"):
        risks.append(f"Adverse weather: {event.weather_condition}")
    if event.is_vip_route:
        risks.append("VIP route — additional security & road closures")
    if event.road_type == "highway":
        risks.append("Highway impact — high speed differential risk")
    if event.nearby_intersections >= 5:
        risks.append(f"Multiple intersections affected ({event.nearby_intersections})")
    if event.num_entry_exit_points < 3:
        risks.append("Limited entry/exit points — bottleneck risk")
    if event.historical_avg_speed_kmph < 20:
        risks.append("Already congested zone (avg speed <20 km/h)")
    if event.time_of_day in ("morning", "evening"):
        risks.append(f"Peak-hour overlap ({event.time_of_day})")
    return risks


def _estimate_delay(severity: int, event: EventInput) -> float:
    """Estimate traffic delay (minutes) from severity and event features."""
    base_delay = severity * 8.0  # 8 min per severity level
    crowd_factor = min(event.expected_crowd / 10_000, 5.0)
    duration_factor = min(event.duration_hours / 4.0, 3.0)
    weather_penalty = {"clear": 0, "rain": 5, "fog": 7, "storm": 12, "heatwave": 3}.get(
        event.weather_condition, 0
    )
    vip_penalty = 10.0 if event.is_vip_route else 0.0
    return round(base_delay + crowd_factor * 3 + duration_factor * 2 + weather_penalty + vip_penalty, 1)


def _recommend_resources(
    severity: int,
    expected_crowd: int = 0,
    duration_hours: float = 1.0,
    road_type: str = "arterial",
    is_vip_route: bool = False,
) -> Dict[str, Any]:
    """Generate resource-allocation recommendation based on severity and context."""
    base = DEFAULT_RESOURCE_MAP.get(severity, DEFAULT_RESOURCE_MAP[3]).copy()

    # Scale by crowd size
    crowd_multiplier = max(1.0, expected_crowd / 10_000)
    for key in base:
        base[key] = math.ceil(base[key] * min(crowd_multiplier, 3.0))

    # Duration uplift (>6 h → shift change)
    if duration_hours > 6:
        base["traffic_personnel"] = math.ceil(base["traffic_personnel"] * 1.5)

    # VIP uplift
    if is_vip_route:
        base["traffic_personnel"] += 5
        base["barricades"] += 10
        base["ambulances"] += 1

    # Highway uplift
    if road_type == "highway":
        base["tow_trucks"] += 2
        base["ambulances"] += 1

    return base


def _generate_fallback_advisory(event_type: str, zone: str, severity: int) -> str:
    """Deterministic fallback advisory when RAG is unavailable."""
    severity_label = SEVERITY_LABELS.get(severity, "Unknown")
    return (
        f"[Auto-Advisory] A **{event_type}** event in **{zone}** has been classified as "
        f"**{severity_label}** (severity {severity}/5).\n\n"
        "**Recommended actions:**\n"
        "1. Deploy traffic personnel at all major intersections in the zone.\n"
        "2. Activate dynamic signage with real-time diversion routes.\n"
        "3. Coordinate with local law-enforcement for crowd and vehicle management.\n"
        "4. Monitor CCTV feeds and adjust signal timings as congestion develops.\n"
        "5. Keep emergency corridors clear for ambulance and fire services.\n\n"
        "_This is a system-generated advisory. For context-aware guidance, ensure the RAG module is operational._"
    )


def _safe_float(val: Any) -> float:
    """Convert a value to float, replacing NaN / Inf with 0.0."""
    try:
        f = float(val)
        return f if math.isfinite(f) else 0.0
    except (TypeError, ValueError):
        return 0.0


# ╔══════════════════════════════════════════════════════════════════════════╗
# ║  Lifespan (startup / shutdown)                                           ║
# ╚══════════════════════════════════════════════════════════════════════════╝

@asynccontextmanager
async def lifespan(app: FastAPI):  # noqa: ARG001
    """Application lifespan: initialise ML engine, RAG, and data on startup."""
    logger.info("=" * 60)
    logger.info("Traffic Command Center — starting up")
    logger.info("=" * 60)

    # --- 1. Historical data ---------------------------------------------------
    state.historical_df = _load_historical_data()
    state.data_loaded = state.historical_df is not None

    # --- 2. ML Engine ---------------------------------------------------------
    try:
        from app_engine import TrafficMLEngine  # type: ignore[import-untyped]

        MODEL_DIR.mkdir(parents=True, exist_ok=True)
        state.ml_engine = TrafficMLEngine(model_dir=str(MODEL_DIR))

        if not state.ml_engine.is_trained():
            logger.info("No pre-trained model found — training from scratch …")
            if state.historical_df is not None and len(state.historical_df) > 0:
                state.ml_engine.train(state.historical_df)
                logger.info("Model training complete.")
            else:
                logger.warning("No data available for training; prediction will use heuristics.")
        else:
            logger.info("Pre-trained model loaded successfully.")
        state.model_loaded = True
    except ImportError:
        logger.warning("app_engine module not found — ML predictions will use heuristic fallback.")
    except Exception as exc:
        logger.error("Failed to initialise ML engine: %s", exc, exc_info=True)

    # --- 3. RAG System --------------------------------------------------------
    try:
        from mitigation_rag import MitigationRAG  # type: ignore[import-untyped]

        state.rag_system = MitigationRAG()
        state.rag_loaded = True
        logger.info("RAG advisory system loaded.")
    except ImportError:
        logger.warning("mitigation_rag module not found — RAG advisory will use fallback text.")
    except Exception as exc:
        logger.error("Failed to initialise RAG system: %s", exc, exc_info=True)

    logger.info(
        "Startup complete  |  model=%s  rag=%s  data=%s",
        state.model_loaded,
        state.rag_loaded,
        state.data_loaded,
    )

    yield  # ← application runs here

    logger.info("Traffic Command Center — shutting down")


# ╔══════════════════════════════════════════════════════════════════════════╗
# ║  FastAPI Application                                                     ║
# ╚══════════════════════════════════════════════════════════════════════════╝

app = FastAPI(
    title="Traffic Command Center API",
    description=(
        "Real-time traffic event severity prediction, resource recommendation, "
        "and RAG-powered mitigation advisory — Flipkart Hackathon Prototype."
    ),
    version="1.0.0",
    lifespan=lifespan,
)

# --- CORS (allow all origins for hackathon demo) ---
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ╔══════════════════════════════════════════════════════════════════════════╗
# ║  Endpoint 1 — Health Check                                              ║
# ╚══════════════════════════════════════════════════════════════════════════╝

@app.get("/api/health", response_model=HealthResponse, tags=["System"])
async def health_check() -> HealthResponse:
    """Return service health including model and data status."""
    total_events = len(state.historical_df) if state.historical_df is not None else 0
    return HealthResponse(
        status="healthy",
        model_loaded=state.model_loaded,
        rag_loaded=state.rag_loaded,
        data_loaded=state.data_loaded,
        total_events=total_events,
        timestamp=datetime.utcnow().isoformat(),
    )


# ╔══════════════════════════════════════════════════════════════════════════╗
# ║  Endpoint 2 — Predict Severity                                          ║
# ╚══════════════════════════════════════════════════════════════════════════╝

@app.post("/api/predict", response_model=PredictionResponse, tags=["Prediction"])
async def predict_severity(event: EventInput) -> PredictionResponse:
    """
    Predict traffic severity for an upcoming event.

    Pipeline:
    1. Run ML model (or heuristic fallback) to get severity & confidence.
    2. Identify risk factors.
    3. Estimate delay.
    4. Recommend resources.
    5. Generate RAG advisory (or fallback).
    """
    logger.info("Prediction requested for event '%s' in zone '%s'", event.event_name, event.zone)

    # --- ML Prediction --------------------------------------------------------
    severity: int = 3
    confidence: float = 0.5

    if state.model_loaded and state.ml_engine is not None:
        try:
            features = _build_feature_dict(event)
            result = state.ml_engine.predict(features)
            severity = int(result.get("severity", 3))
            confidence = float(result.get("confidence", 0.5))
        except Exception as exc:
            logger.error("ML prediction failed — falling back to heuristic: %s", exc)
            severity, confidence = _heuristic_severity(event), 0.4
    else:
        severity, confidence = _heuristic_severity(event), 0.35

    severity = max(1, min(5, severity))
    severity_label = SEVERITY_LABELS.get(severity, "Unknown")

    # --- Risk Factors ---------------------------------------------------------
    risk_factors = _identify_risk_factors(event)

    # --- Delay Estimate -------------------------------------------------------
    estimated_delay = _estimate_delay(severity, event)

    # --- Resource Recommendation ----------------------------------------------
    resources = _recommend_resources(
        severity=severity,
        expected_crowd=event.expected_crowd,
        duration_hours=event.duration_hours,
        road_type=event.road_type,
        is_vip_route=event.is_vip_route,
    )

    # --- RAG Advisory ---------------------------------------------------------
    advisory = _get_rag_advisory(event, severity)

    return PredictionResponse(
        severity=severity,
        severity_label=severity_label,
        confidence=round(confidence, 4),
        estimated_delay_min=estimated_delay,
        risk_factors=risk_factors,
        recommended_resources=resources,
        rag_advisory=advisory,
    )


def _heuristic_severity(event: EventInput) -> int:
    """Rule-based severity when ML model is unavailable."""
    score = 0.0
    score += min(event.expected_crowd / 10_000, 5.0)
    score += min(event.duration_hours / 3.0, 3.0)
    if event.weather_condition in ("storm", "fog"):
        score += 2
    elif event.weather_condition == "rain":
        score += 1
    if event.is_vip_route:
        score += 1.5
    if event.road_type == "highway":
        score += 1
    if event.time_of_day in ("morning", "evening"):
        score += 0.5
    score += event.nearby_intersections * 0.3
    score -= event.num_entry_exit_points * 0.2

    # Map continuous score → 1-5
    if score <= 2:
        return 1
    elif score <= 4:
        return 2
    elif score <= 6:
        return 3
    elif score <= 8:
        return 4
    else:
        return 5


def _get_rag_advisory(event: EventInput, severity: int) -> str:
    """Attempt RAG advisory; fall back to deterministic text on failure."""
    if state.rag_loaded and state.rag_system is not None:
        try:
            advisory: str = state.rag_system.advise(
                event_type=event.event_type,
                zone=event.zone,
                severity=severity,
                expected_crowd=event.expected_crowd,
                weather_condition=event.weather_condition,
                time_of_day=event.time_of_day,
            )
            return advisory
        except Exception as exc:
            logger.error("RAG advisory failed: %s", exc)
    return _generate_fallback_advisory(event.event_type, event.zone, severity)


# ╔══════════════════════════════════════════════════════════════════════════╗
# ║  Endpoint 3 — Standalone Resource Recommendation                        ║
# ╚══════════════════════════════════════════════════════════════════════════╝

@app.post("/api/recommend", response_model=Dict[str, Any], tags=["Resources"])
async def recommend_resources(req: ResourceRequest) -> Dict[str, Any]:
    """Return resource recommendation for a given severity and context."""
    resources = _recommend_resources(
        severity=req.severity,
        expected_crowd=req.expected_crowd,
        duration_hours=req.duration_hours,
        road_type=req.road_type,
        is_vip_route=req.is_vip_route,
    )
    return {
        "severity": req.severity,
        "severity_label": SEVERITY_LABELS.get(req.severity, "Unknown"),
        "recommended_resources": resources,
    }


# ╔══════════════════════════════════════════════════════════════════════════╗
# ║  Endpoint 4 — Standalone RAG Advisory                                   ║
# ╚══════════════════════════════════════════════════════════════════════════╝

@app.post("/api/rag/advise", tags=["RAG"])
async def rag_advise(req: RAGRequest) -> Dict[str, str]:
    """Generate a RAG-powered mitigation advisory or deterministic fallback."""
    if state.rag_loaded and state.rag_system is not None:
        try:
            advisory: str = state.rag_system.advise(
                event_type=req.event_type,
                zone=req.zone,
                severity=req.severity,
                expected_crowd=req.expected_crowd,
                weather_condition=req.weather_condition,
                time_of_day=req.time_of_day,
            )
            return {"advisory": advisory, "source": "rag"}
        except Exception as exc:
            logger.error("RAG advisory failed: %s", exc)

    return {
        "advisory": _generate_fallback_advisory(req.event_type, req.zone, req.severity),
        "source": "fallback",
    }


# ╔══════════════════════════════════════════════════════════════════════════╗
# ║  Endpoint 5 — List Historical Events                                    ║
# ╚══════════════════════════════════════════════════════════════════════════╝

@app.get("/api/events", tags=["Events"])
async def list_events(
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(20, ge=1, le=100, description="Items per page"),
    event_type: Optional[str] = Query(None, description="Filter by event type"),
    zone: Optional[str] = Query(None, description="Filter by zone"),
) -> Dict[str, Any]:
    """Return paginated, filterable list of historical events."""
    if state.historical_df is None or state.historical_df.empty:
        return {"events": [], "total": 0, "page": page, "page_size": page_size}

    df = state.historical_df.copy()

    # Apply filters
    if event_type:
        df = df[df["event_type"].str.lower() == event_type.lower()]
    if zone:
        df = df[df["zone"].str.lower() == zone.lower()]

    total = len(df)
    start = (page - 1) * page_size
    end = start + page_size
    page_df = df.iloc[start:end]

    # Replace NaN with None for JSON serialisation
    events = page_df.where(page_df.notna(), None).to_dict(orient="records")

    return {
        "events": events,
        "total": total,
        "page": page,
        "page_size": page_size,
        "total_pages": math.ceil(total / page_size) if total else 0,
    }


# ╔══════════════════════════════════════════════════════════════════════════╗
# ║  Endpoint 6 — Overall Analytics Summary                                 ║
# ╚══════════════════════════════════════════════════════════════════════════╝

@app.get("/api/analytics/summary", response_model=AnalyticsResponse, tags=["Analytics"])
async def analytics_summary() -> AnalyticsResponse:
    """Aggregate analytics across all historical events."""
    if state.historical_df is None or state.historical_df.empty:
        return AnalyticsResponse(
            total_events=0,
            avg_severity=0.0,
            severity_distribution={},
            top_zones=[],
            event_type_stats=[],
        )

    df = state.historical_df

    # Severity distribution
    sev_col = "severity" if "severity" in df.columns else None
    if sev_col:
        sev_counts = df[sev_col].value_counts().sort_index()
        severity_distribution = {
            SEVERITY_LABELS.get(int(k), str(k)): int(v) for k, v in sev_counts.items()
        }
        avg_severity = _safe_float(df[sev_col].mean())
    else:
        severity_distribution = {}
        avg_severity = 0.0

    # Top zones
    if "zone" in df.columns:
        zone_counts = df["zone"].value_counts().head(10)
        top_zones = [{"zone": z, "event_count": int(c)} for z, c in zone_counts.items()]
    else:
        top_zones = []

    # Event type stats
    if "event_type" in df.columns:
        type_groups = df.groupby("event_type")
        event_type_stats = []
        for etype, group in type_groups:
            entry: Dict[str, Any] = {"event_type": etype, "count": len(group)}
            if sev_col:
                entry["avg_severity"] = round(_safe_float(group[sev_col].mean()), 2)
            event_type_stats.append(entry)
        event_type_stats.sort(key=lambda x: x["count"], reverse=True)
    else:
        event_type_stats = []

    return AnalyticsResponse(
        total_events=len(df),
        avg_severity=round(avg_severity, 2),
        severity_distribution=severity_distribution,
        top_zones=top_zones,
        event_type_stats=event_type_stats,
    )


# ╔══════════════════════════════════════════════════════════════════════════╗
# ║  Endpoint 7 — Zone-specific Analytics                                   ║
# ╚══════════════════════════════════════════════════════════════════════════╝

@app.get("/api/analytics/city/{zone}", tags=["Analytics"])
async def zone_analytics(zone: str) -> Dict[str, Any]:
    """Return analytics scoped to a specific city zone."""
    if state.historical_df is None or state.historical_df.empty:
        raise HTTPException(status_code=404, detail=f"No data available for zone '{zone}'")

    df = state.historical_df
    zone_df = df[df["zone"].str.lower() == zone.lower()] if "zone" in df.columns else pd.DataFrame()

    if zone_df.empty:
        raise HTTPException(status_code=404, detail=f"No events found for zone '{zone}'")

    sev_col = "severity" if "severity" in zone_df.columns else None

    result: Dict[str, Any] = {
        "zone": zone,
        "total_events": len(zone_df),
        "avg_severity": round(_safe_float(zone_df[sev_col].mean()), 2) if sev_col else None,
    }

    if "event_type" in zone_df.columns:
        result["event_types"] = zone_df["event_type"].value_counts().to_dict()

    if sev_col:
        sev_dist = zone_df[sev_col].value_counts().sort_index()
        result["severity_distribution"] = {
            SEVERITY_LABELS.get(int(k), str(k)): int(v) for k, v in sev_dist.items()
        }

    if "expected_crowd" in zone_df.columns:
        result["avg_crowd"] = round(_safe_float(zone_df["expected_crowd"].mean()), 0)
        result["max_crowd"] = int(zone_df["expected_crowd"].max())

    return result


# ╔══════════════════════════════════════════════════════════════════════════╗
# ║  Endpoint 8 — Event-type Analytics                                      ║
# ╚══════════════════════════════════════════════════════════════════════════╝

@app.get("/api/analytics/event-types", tags=["Analytics"])
async def event_type_analytics() -> List[Dict[str, Any]]:
    """Return per-event-type analytics (count, avg severity, avg crowd)."""
    if state.historical_df is None or state.historical_df.empty:
        return []

    df = state.historical_df
    if "event_type" not in df.columns:
        return []

    sev_col = "severity" if "severity" in df.columns else None
    crowd_col = "expected_crowd" if "expected_crowd" in df.columns else None

    results: List[Dict[str, Any]] = []
    for etype, group in df.groupby("event_type"):
        entry: Dict[str, Any] = {"event_type": etype, "count": len(group)}
        if sev_col:
            entry["avg_severity"] = round(_safe_float(group[sev_col].mean()), 2)
            entry["max_severity"] = int(group[sev_col].max())
        if crowd_col:
            entry["avg_crowd"] = round(_safe_float(group[crowd_col].mean()), 0)
        results.append(entry)

    results.sort(key=lambda x: x["count"], reverse=True)
    return results


# ╔══════════════════════════════════════════════════════════════════════════╗
# ║  Endpoint 9 — Model Retraining                                         ║
# ╚══════════════════════════════════════════════════════════════════════════╝

@app.post("/api/model/retrain", response_model=RetrainResponse, tags=["Model"])
async def retrain_model() -> RetrainResponse:
    """Trigger model retraining on the current historical dataset."""
    if state.ml_engine is None:
        raise HTTPException(status_code=503, detail="ML engine not loaded — cannot retrain.")

    if state.historical_df is None or state.historical_df.empty:
        raise HTTPException(status_code=400, detail="No historical data available for training.")

    try:
        logger.info("Retraining model on %d events …", len(state.historical_df))
        metrics = state.ml_engine.train(state.historical_df)
        state.model_loaded = True
        logger.info("Retraining complete. Metrics: %s", metrics)
        return RetrainResponse(
            status="success",
            message=f"Model retrained on {len(state.historical_df)} events.",
            metrics=metrics if isinstance(metrics, dict) else None,
            timestamp=datetime.utcnow().isoformat(),
        )
    except Exception as exc:
        logger.error("Retraining failed: %s", exc, exc_info=True)
        raise HTTPException(status_code=500, detail=f"Retraining failed: {exc}") from exc


# ╔══════════════════════════════════════════════════════════════════════════╗
# ║  Endpoint 10 — Feature Importance                                       ║
# ╚══════════════════════════════════════════════════════════════════════════╝

@app.get("/api/model/feature-importance", tags=["Model"])
async def feature_importance() -> Dict[str, Any]:
    """Return feature importance scores from the trained model."""
    if state.ml_engine is None or not state.model_loaded:
        raise HTTPException(status_code=503, detail="ML model not available.")

    try:
        importance: Dict[str, float] = state.ml_engine.get_feature_importance()
        # Sort descending by importance value
        sorted_importance = dict(sorted(importance.items(), key=lambda x: x[1], reverse=True))
        return {
            "feature_importance": sorted_importance,
            "total_features": len(sorted_importance),
        }
    except AttributeError:
        raise HTTPException(
            status_code=501,
            detail="Feature importance not supported by the current model.",
        )
    except Exception as exc:
        logger.error("Failed to retrieve feature importance: %s", exc)
        raise HTTPException(status_code=500, detail=str(exc)) from exc


# ╔══════════════════════════════════════════════════════════════════════════╗
# ║  Endpoint 11 — List Zones                                               ║
# ╚══════════════════════════════════════════════════════════════════════════╝

@app.get("/api/zones", tags=["Zones"])
async def list_zones() -> List[Dict[str, Any]]:
    """List all known zones with event counts and average severity."""
    if state.historical_df is None or "zone" not in state.historical_df.columns:
        return []

    df = state.historical_df
    sev_col = "severity" if "severity" in df.columns else None

    zones: List[Dict[str, Any]] = []
    for zone_name, group in df.groupby("zone"):
        entry: Dict[str, Any] = {"zone": zone_name, "event_count": len(group)}
        if sev_col:
            entry["avg_severity"] = round(_safe_float(group[sev_col].mean()), 2)
        if "expected_crowd" in group.columns:
            entry["total_crowd"] = int(group["expected_crowd"].sum())
        zones.append(entry)

    zones.sort(key=lambda x: x["event_count"], reverse=True)
    return zones


# ╔══════════════════════════════════════════════════════════════════════════╗
# ║  Entrypoint                                                              ║
# ╚══════════════════════════════════════════════════════════════════════════╝

if __name__ == "__main__":
    uvicorn.run(
        "server:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info",
    )
