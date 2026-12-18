from src.tools.common import load, tracked, normalize_id
from src.tools.schemas import ClaimInput

@tracked
def get_claim_details(claim_id: str):
    """Look up an existing claim by ID. Never invent claim details."""
    claim_id = ClaimInput(claim_id=normalize_id(claim_id)).claim_id
    for claim in load('claims.json'):
        if claim['claim_id'] == claim_id:
            return {'ok': True, **claim}
    return {'ok': False, 'error_code': 'CLAIM_NOT_FOUND'}
