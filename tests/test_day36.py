"""Pytest without paid Gemini calls: verify the graph using mocked routing."""
from src.workflow import day36

def test_claim_route(monkeypatch):
    monkeypatch.setattr(day36, 'supervisor', lambda state: {'route': 'claims'})
    graph = day36.build_graph()
    assert graph.invoke({'question': 'Status of clm1004'})['route'] == 'claims'
    from src.agents.day36_agents import claims_agent
    assert 'under_review' in claims_agent({'question':'Status of clm1004'})['answer']

def test_unknown_claim():
    from src.agents.day36_agents import claims_agent
    assert claims_agent({'question':'Review clm9999'})['answer'] == 'CLAIM_NOT_FOUND'

def test_routing_error():
    assert day36.routing_error({})['agent_used'] == 'error'

def test_valid_routes():
    assert day36.Route(agent='knowledge').agent == 'knowledge'
