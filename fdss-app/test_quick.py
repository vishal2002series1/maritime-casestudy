"""Quick validation of CSV-direct DataStore approach."""
import sys
sys.path.insert(0, '.')
import logging
logging.basicConfig(level=logging.INFO)

from backend.data_store import load_all_data
from backend.correlation.engine_df import compute_all_exposures
from backend.services.fleet_service_df import get_fleet_overview, get_vessel_detail, get_safety_feed, get_system_status

store = load_all_data()
compute_all_exposures(store)

overview = get_fleet_overview(store)
print(f"\nFleet: {len(overview)} vessels, {len(store.exposures)} exposures")
print("\nTop 5 vessels:")
for v in overview[:5]:
    print(f"  {v['vessel_name']:20s}  score={v['attention_score']:5.1f}  exposures={v['exposure_count']}")

# Vessel detail
vid = overview[0]["vessel_id"]
detail = get_vessel_detail(store, vid)
print(f"\nDetail for {detail['vessel']['vessel_name']}:")
for key in ["voyages", "port_calls", "noon_reports", "work_orders", "crew", "certificates", "exposures"]:
    print(f"  {key}: {len(detail.get(key, []))} records")

# Safety feed
safety = get_safety_feed(store)
print(f"\nSafety feed: {len(safety['safety_exposures'])} safety events")

# System status
status = get_system_status(store)
print(f"System status: {len(status)} sources tracked")

print("\nAll tests passed!")
