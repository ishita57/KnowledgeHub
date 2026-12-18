import pytest
from src.workflow import day37

def test_saved_state(monkeypatch):
    monkeypatch.setattr(day37, 'supervisor', lambda s: {'route': 'claims'})
    monkeypatch.setattr(day37, 'claims_agent', lambda s: {'answer': 'under_review', 'agent_used': 'claims'})
    monkeypatch.setattr(day37, 'workflow', day37.build_graph())
    result = day37.run_checkpointed('Status CLM-1004?', 'test-37-a')
    assert result['saved_state']['answer'] == 'under_review'
    assert day37.get_saved_state('test-37-a')['route'] == 'claims'

def test_thread_isolation(monkeypatch):
    monkeypatch.setattr(day37, 'supervisor', lambda s: {'route': 'claims'})
    monkeypatch.setattr(day37, 'claims_agent', lambda s: {'answer': s['question'], 'agent_used': 'claims'})
    monkeypatch.setattr(day37, 'workflow', day37.build_graph())
    day37.run_checkpointed('first', 'test-37-b')
    day37.run_checkpointed('second', 'test-37-c')
    assert day37.get_saved_state('test-37-b')['answer'] == 'first'
    assert day37.get_saved_state('test-37-c')['answer'] == 'second'

def test_empty_question():
    with pytest.raises(ValueError, match='Enter a question'):
        day37.run_checkpointed(' ', 'test-empty')
