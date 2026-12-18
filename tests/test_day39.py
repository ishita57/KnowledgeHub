from src.workflow import day39

def test_invalid_input():
    assert day39.safe_review(' ')['error_code'] == 'INVALID_INPUT'

def test_missing_claim(monkeypatch):
    monkeypatch.setattr(day39, 'run_workflow', lambda q: {'answer': 'CLAIM_NOT_FOUND', 'route': 'claims'})
    assert day39.safe_review('Review CLM-9999')['error_code'] == 'CLAIM_NOT_FOUND'

def test_workflow_failure(monkeypatch):
    def fail(q):
        raise RuntimeError('internal failure')
    monkeypatch.setattr(day39, 'run_workflow', fail)
    assert day39.safe_review('Review CLM-1004')['error_code'] == 'WORKFLOW_ERROR'

def test_supervisor_unavailable(monkeypatch):
    monkeypatch.setattr(day39, 'run_workflow', lambda q: {'answer': 'Supervisor unavailable.', 'route': 'error'})
    assert day39.safe_review('Review CLM-1004')['error_code'] == 'SUPERVISOR_UNAVAILABLE'

def test_success(monkeypatch):
    monkeypatch.setattr(day39, 'run_workflow', lambda q: {'answer': 'under_review', 'agent_used': 'claims'})
    assert day39.safe_review('Review CLM-1004')['ok']
