from src.tools.claims import get_claim_details
from src.tools.policy import lookup_policy_coverage
from src.tools.estimates import calculate_repair_estimate

def test_complete_claim_flow():
    claim = get_claim_details('CLM-1004')
    assert claim['ok']
    coverage = lookup_policy_coverage(claim['policy_number'], claim['incident_date'], claim['damage_type'])
    estimate = calculate_repair_estimate(claim['damage_type'], claim['vehicle_type'], claim['severity'])
    assert coverage['coverage_result'] == 'needs_review'
    assert estimate['ok'] and estimate['total'] == 29500.0

def test_missing_claim_stops_flow():
    claim = get_claim_details('CLM-9999')
    assert claim['error_code'] == 'CLAIM_NOT_FOUND'
