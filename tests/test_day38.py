import pytest
from src.workflow import day38

def test_callback_events():
    cb = day38.SimpleCallback()
    cb.on_llm_start({}, ['hello'])
    cb.on_llm_end(None)
    cb.on_tool_start({}, 'input')
    cb.on_tool_end('output')
    assert cb.events == ['LLM started', 'LLM finished', 'Tool started', 'Tool finished']

def test_workflow_passes_callbacks(monkeypatch):
    class FakeWorkflow:
        def invoke(self, state, config):
            config['callbacks'][0].on_chain_start({}, state)
            config['callbacks'][0].on_chain_end({'answer': 'done'})
            return {'answer': 'done', 'agent_used': 'claims'}
    monkeypatch.setattr(day38, 'workflow', FakeWorkflow())
    result = day38.run_with_callbacks('Status CLM-1004?')
    assert result['agent_used'] == 'claims'
    assert result['events'] == ['Chain started', 'Chain finished']

def test_empty_question():
    with pytest.raises(ValueError, match='Enter a question'):
        day38.run_with_callbacks(' ')
