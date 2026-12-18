from src.workflow.day40 import evaluate

def test_rag_facts_and_sources():
    cases = [{'id': 'Q01', 'question': 'policy?', 'expected_sources': ['POL-001'], 'answer_facts': ['accidental']}]
    run = lambda q: {'answer': 'Accidental damage', 'citations': [{'document_id': 'POL-001'}]}
    assert evaluate(run, cases)['passed'] == 1

def test_missing_source_fails():
    cases = [{'id': 'Q01', 'question': 'policy?', 'expected_sources': ['POL-001'], 'answer_facts': ['accidental']}]
    assert evaluate(lambda q: {'answer': 'accidental', 'citations': []}, cases)['passed'] == 0

def test_unanswerable_abstains():
    cases = [{'id': 'Q19', 'question': 'unknown?', 'expected_sources': [], 'answer_facts': [], 'unanswerable': True}]
    assert evaluate(lambda q: {'answer': 'I do not know based on the documents.', 'abstained': True}, cases)['passed'] == 1

def test_unanswerable_hallucination_fails():
    cases = [{'id': 'Q19', 'question': 'unknown?', 'expected_sources': [], 'answer_facts': [], 'unanswerable': True}]
    assert evaluate(lambda q: {'answer': 'The limit is 5000', 'abstained': False}, cases)['passed'] == 0

def test_api_failure_fails_safely():
    cases = [{'id': 'Q01', 'question': 'policy?', 'expected_sources': [], 'answer_facts': []}]
    def fail(q): raise RuntimeError('offline')
    assert evaluate(fail, cases)['passed'] == 0
