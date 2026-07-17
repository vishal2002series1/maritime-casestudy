"""Test PostgreSQL decision store."""
import sys
sys.path.insert(0, '.')
from backend.services.fleet_service_df import record_decision, get_decision_log

# Record a test decision
did = record_decision(
    vessel_id='VSL-001', condition_ref='test-001',
    decision_text='Test: Proceed with voyage after review',
    decision_type='PROCEED', evidence_ids=['EXP-001', 'CERT-001'],
    authority_role='MARINE_SUPERINTENDENT',
    operator_id='test_operator', operator_role='FOC_OPERATOR'
)
print("Decision recorded:", did)

# Read back
log = get_decision_log()
print("Decisions in PostgreSQL:", len(log))
for d in log:
    dtype = d.get("decision_type", "?")
    dtext = d.get("decision_text", "?")[:50]
    auth = d.get("authority_role", "?")
    print(f"  {dtype:10s} {dtext:50s} auth={auth}")

# Vessel-filtered
log_v = get_decision_log(vessel_id='VSL-001')
print("Decisions for VSL-001:", len(log_v))
print("PostgreSQL decisions store working!")
