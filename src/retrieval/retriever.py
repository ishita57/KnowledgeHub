from src.retrieval.dense import dense_search
from src.retrieval.lexical import bm25_search
from src.retrieval.fusion import rrf
from src.retrieval.filters import allowed

def retrieve(question, method='hybrid', top_k=5, source_types=None, role=None):
    if role not in ('claims_officer','claims_reviewer'):
        return []
    # Filter all candidates before they reach Gemini.
    dense = [d for d in dense_search(question, 24, source_types) if allowed(d['metadata'],role)]
    lexical = [d for d in bm25_search(question, 24, source_types) if allowed(d['metadata'],role)]
    if method == 'dense': return dense[:top_k]
    if method == 'bm25': return lexical[:top_k]
    if method == 'hybrid': return rrf([dense,lexical],top_k=top_k)
    raise ValueError('Choose dense, bm25 or hybrid')
