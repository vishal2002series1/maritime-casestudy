"""FDSS Application Configuration."""
import os
from pathlib import Path

# Paths
APP_DIR = Path(__file__).parent.parent
PROJECT_ROOT = APP_DIR.parent
DATA_DIR = PROJECT_ROOT / "data" / "raw"
REFERENCE_DIR = PROJECT_ROOT / "data" / "reference"

# PostgreSQL connection (decisions store only — evidence stays in-memory DataFrames)
PG_HOST = os.environ.get("FDSS_PG_HOST", "localhost")
PG_PORT = int(os.environ.get("FDSS_PG_PORT", "5433"))
PG_DB = os.environ.get("FDSS_PG_DB", "fdss")
PG_USER = os.environ.get("FDSS_PG_USER", "fdss")
PG_PASSWORD = os.environ.get("FDSS_PG_PASSWORD", "fdss_local_dev")

# Azure OpenAI
AZURE_OPENAI_ENDPOINT = os.environ.get("AZURE_OPENAI_ENDPOINT", "")
AZURE_OPENAI_KEY = os.environ.get("AZURE_OPENAI_KEY", os.environ.get("AZURE_OPENAI_API_KEY", ""))
AZURE_OPENAI_DEPLOYMENT = os.environ.get(
    "AZURE_OPENAI_DEPLOYMENT",
    os.environ.get("AZURE_OPENAI_CHAT_DEPLOYMENT", "gpt-4o"),
)
AZURE_OPENAI_API_VERSION = os.environ.get("AZURE_OPENAI_API_VERSION", "2024-08-01-preview")

# Operating window
OPERATING_WINDOW_START = "2026-06-08T00:00:00Z"
OPERATING_WINDOW_END = "2026-06-12T23:59:59Z"

# Staleness thresholds (hours)
STALENESS_THRESHOLDS = {
    "ais_position": 12,
    "noon_report": 26,
    "engine_telemetry": 6,
    "bunker_inventory": 48,
    "crew_rest": 26,
}

# Domain weights for attention scoring (safety/env cannot be reduced)
DOMAIN_WEIGHTS = {
    "SAFETY": 1.0,
    "ENVIRONMENTAL": 1.0,
    "TECHNICAL": 0.9,
    "CREW": 0.9,
    "CARGO": 0.8,
    "COMMERCIAL": 0.7,
    "CYBER": 0.8,
    "DATA_INTEGRITY": 0.8,
}

# Severity scores
SEVERITY_SCORES = {
    "CRITICAL": 10,
    "HIGH": 7,
    "MEDIUM": 4,
    "LOW": 1,
}

# User roles
ROLES = [
    "FOC_OPERATOR",
    "MARINE_SUPERINTENDENT",
    "TECHNICAL_SUPERINTENDENT",
    "DPA",
    "CREWING_MANAGER",
    "CARGO_CONTROL",
    "ENVIRONMENTAL_COMPLIANCE",
    "CHARTERING_COMMERCIAL",
    "PROCUREMENT_BUNKER",
    "CYBER_ITOT",
    "FLEET_DIRECTOR",
]

# Role-based access restrictions
ROLE_ACCESS = {
    "crew_detail": {"CREWING_MANAGER", "DPA", "FLEET_DIRECTOR"},
    "cyber_events": {"CYBER_ITOT", "FLEET_DIRECTOR"},
    "safety_feed": {"DPA", "FLEET_DIRECTOR"},
    "decision_audit": {"DPA", "FLEET_DIRECTOR"},
    "all_domains": set(ROLES),
}

# Safety event categories that cannot be deferred by commercial roles
SAFETY_CATEGORIES = {
    "INCIDENT",
    "NEAR_MISS",
    "CERTIFICATE_EXPIRY",
    "REST_HOUR_BREACH",
    "DG_SEGREGATION",
    "BALLAST_NONCOMPLIANCE",
    "POLLUTION_RISK",
}

COMMERCIAL_ROLES = {"CHARTERING_COMMERCIAL", "PROCUREMENT_BUNKER"}
