import pytest
from pydantic import ValidationError
from src.tools.claims import get_claim_details
from src.tools.policy import lookup_policy_coverage
from src.tools.estimates import calculate_repair_estimate


def test_claim_found():
    result = get_claim_details('CLM-1004')
    assert result['ok'] and result['policy_number'] == 'POLICY-5004'
    assert result['claim_status'] == 'under_review'


def test_claim_missing():
    assert get_claim_details('CLM-9999') == {'ok': False, 'error_code': 'CLAIM_NOT_FOUND'}

@pytest.mark.parametrize('policy,day,damage,expected', [
    ('POLICY-5004', '2026-10-18', 'front_bumper', 'needs_review'),
    ('POLICY-5005', '2026-02-12', 'side_mirror', 'not_covered'),
    ('POLICY-5002', '2026-03-18', 'front_bumper', 'not_covered'),
    ('POLICY-5007', '2026-08-12', 'front_fender', 'not_covered'),
])
def test_coverage(policy, day, damage, expected):
    assert lookup_policy_coverage(policy, day, damage)['coverage_result'] == expected


def test_invalid_date():
    with pytest.raises(ValidationError):
        lookup_policy_coverage('POLICY-5004', '2026-99-99', 'front_bumper')


def test_estimate_repeatable():
    a = calculate_repair_estimate('front_bumper', 'hatchback', 'moderate')
    b = calculate_repair_estimate('front_bumper', 'hatchback', 'moderate')
    assert a == b and a['currency'] == 'INR' and a['total'] == 29500.0


def test_invalid_damage():
    assert calculate_repair_estimate('unknown_part', 'hatchback', 'moderate')['error_code'] == 'VALIDATION_ERROR'
