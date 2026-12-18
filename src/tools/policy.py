from src.tools.common import load, tracked, normalize_id
from src.tools.schemas import CoverageInput

@tracked
def lookup_policy_coverage(policy_number: str, incident_date: str, damage_type: str):
    """Check policy dates, cancellation and coverage using Python rules, not Gemini."""
    data = CoverageInput(policy_number=normalize_id(policy_number),incident_date=incident_date,damage_type=damage_type)
    policy = next((p for p in load('policies.json') if p['policy_number'] == data.policy_number), None)
    if not policy:
        return {'ok': False, 'error_code': 'POLICY_NOT_FOUND'}
    known = {c['damage_type'] for c in load('claims.json')}
    if data.damage_type not in known:
        return {'ok': False, 'error_code': 'VALIDATION_ERROR', 'message': 'Unknown damage type'}
    rules = {r['rule_id']: r for r in load('coverage_rules.json')['rules']}
    day = data.incident_date.isoformat()
    active = policy['effective_date'] <= day <= policy['expiry_date']
    cancelled = policy.get('cancelled_effective_date')
    if not active:
        rule = 'PERIOD-001'
    elif cancelled and cancelled <= day:
        rule = 'CANCEL-001'
        active = False
    elif policy['policy_type'] == 'third_party_only':
        rule = 'TP-OWN-001'
    elif data.damage_type == 'engine_failure':
        rule = 'WEAR-001'
    elif data.damage_type == 'theft':
        rule = 'THEFT-001'
    elif data.damage_type == 'fire_damage':
        rule = 'FIRE-001'
    else:
        rule = 'OD-ACC-001'
    selected = rules[rule]
    return {'ok': True, 'policy_number': policy_number, 'policy_active_on_date': active,
            'coverage_result': selected['result'], 'applicable_clause_ids': [policy['document_id']],
            'exclusions_checked': ['policy period', 'cancellation', 'own damage', 'mechanical breakdown'],
            'deterministic_rule_ids': [rule], 'explanation': selected['reason'],
            'preliminary': True}
