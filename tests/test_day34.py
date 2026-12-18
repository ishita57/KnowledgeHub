from src.retrieval.filters import allowed
from src.memory.session import add_message, get_history

def test_roles():
    doc={'access_level':'claims_reviewer'}
    assert not allowed(doc,'claims_officer')
    assert allowed(doc,'claims_reviewer')
    assert not allowed(doc,None)

def test_session_isolation():
    add_message('A','user','comprehensive policy')
    assert get_history('B') == []
