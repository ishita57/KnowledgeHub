from src.retrieval.fusion import rrf
from src.rag.chain import ask_question

def test_rrf_no_duplicates():
    item={'id':'one','text':'example','metadata':{}}
    assert len(rrf([[item],[item]]))==1

def test_empty_question():
    assert ask_question('')['abstained']
