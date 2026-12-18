"""Day 39: simple input and workflow failure handling."""
from src.workflow.day36 import run_workflow

def safe_review(question):
    if not isinstance(question, str) or not question.strip():
        return {'ok': False, 'error_code': 'INVALID_INPUT', 'answer': 'Please enter a request.'}
    try:
        result = run_workflow(question.strip())
    except Exception:
        return {'ok': False, 'error_code': 'WORKFLOW_ERROR', 'answer': 'Unable to complete the request. Please retry.'}
    answer = str(result.get('answer', ''))
    if 'CLAIM_NOT_FOUND' in answer:
        return {'ok': False, 'error_code': 'CLAIM_NOT_FOUND', 'answer': 'Claim not found.'}
    if result.get('route') == 'error' or result.get('agent_used') == 'error':
        return {'ok': False, 'error_code': 'SUPERVISOR_UNAVAILABLE', 'answer': 'AI routing unavailable. Please retry.'}
    if not answer.strip():
        return {'ok': False, 'error_code': 'EMPTY_RESPONSE', 'answer': 'No answer available.'}
    return {'ok': True, 'error_code': None, 'answer': answer, 'agent_used': result.get('agent_used')}
