"""Day 40: evaluate existing RAG golden questions, without duplicating the dataset."""
import json
from pathlib import Path
from src.rag.chain import ask_question

ROOT = Path(__file__).resolve().parents[2]
CANDIDATES = [ROOT / 'evaluation/rag_golden_questions.json',
              ROOT / 'data/evaluation/rag_golden_questions.json']

def evaluate(run=None, cases=None):
    run = run or (lambda q: ask_question(q, role='claims_officer'))
    if cases is None:
        path = next((p for p in CANDIDATES if p.exists()), None)
        if path is None:
            raise FileNotFoundError('Place existing rag_golden_questions.json in evaluation/ or data/evaluation/')
        cases = json.loads(path.read_text(encoding='utf-8'))
    results = []
    for case in cases:
        try:
            output = run(case['question'])
            answer = str(output.get('answer', '')).lower()
            sources = {c.get('document_id') for c in output.get('citations', [])}
            expected = set(case.get('expected_sources', []))
            if case.get('unanswerable', False):
                passed = bool(output.get('abstained')) or 'i do not know based on the documents' in answer
                results.append({'id': case['id'], 'abstained_ok': passed, 'passed': passed})
            else:
                source_ok = expected.issubset(sources)
                facts = case.get('answer_facts', [])
                facts_found = sum(fact.lower() in answer for fact in facts)
                fact_score = facts_found / len(facts) if facts else 1.0
                results.append({'id': case['id'], 'source_ok': source_ok,
                                'facts_found': facts_found, 'facts_total': len(facts),
                                'fact_score': fact_score, 'passed': source_ok and fact_score == 1.0})
        except Exception:
            results.append({'id': case['id'], 'passed': False, 'error': 'Evaluation request failed'})
    return {'passed': sum(r['passed'] for r in results), 'total': len(results), 'results': results}
