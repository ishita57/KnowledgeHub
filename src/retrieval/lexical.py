import re
from rank_bm25 import BM25Okapi
from src.ingestion.indexer import open_database

def bm25_search(question, k=8, source_types=None):
    rows = open_database().get(include=['documents','metadatas'])
    docs = [(i,t,m) for i,t,m in zip(rows['ids'],rows['documents'],rows['metadatas'])
            if not source_types or m.get('source_type') in source_types]
    if not docs: return []
    tokenize = lambda s: re.findall(r'\w+', s.lower())
    scores = BM25Okapi([tokenize(t) for _,t,_ in docs]).get_scores(tokenize(question))
    ranked = sorted(zip(scores,docs), key=lambda x:float(x[0]), reverse=True)[:k]
    return [{'id':i,'text':t,'metadata':m} for _,(i,t,m) in ranked]
