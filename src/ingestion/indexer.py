from collections import Counter
from langchain_chroma import Chroma
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from src.config.settings import CHROMA
from src.ingestion.loaders import load_documents
from src.ingestion.metadata import validate_metadata
from src.ingestion.chunking import chunk_documents

def open_database():
    return Chroma(collection_name='knowledgehub_claims', persist_directory=str(CHROMA),
                  embedding_function=GoogleGenerativeAIEmbeddings(model='models/gemini-embedding-001'))

def index_documents():
    docs, errors = load_documents()
    docs, bad, warnings = validate_metadata(docs)
    errors += bad
    if errors or len({d.metadata['document_id'] for d in docs}) != 19:
        return {'errors':errors or ['Expected 19 PDFs'], 'warnings':warnings}
    chunks = chunk_documents(docs)
    ids = [f"{c.metadata['document_id']}-chunk-{c.metadata['chunk_index']}" for c in chunks]
    db = open_database()
    old = db.get(include=['documents','metadatas'])
    saved = {i:(text,meta) for i,text,meta in zip(old['ids'],old['documents'],old['metadatas'])}
    changed = [(i,c) for i,c in zip(ids,chunks) if saved.get(i) != (c.page_content,c.metadata)]
    stale = list(set(old['ids']) - set(ids))
    if stale: db.delete(ids=stale)
    if changed: db.add_documents([c for i,c in changed], ids=[i for i,c in changed])
    return {'documents':19,'chunks':len(chunks),'updated':len(changed),
            'skipped':len(chunks)-len(changed),'errors':[], 'warnings':warnings}

def get_ingestion_report():
    rows = open_database().get(include=['metadatas'])
    return {'documents':len({m['document_id'] for m in rows['metadatas']}),
            'chunks':len(rows['ids']),
            'by_source_type':dict(Counter(m['source_type'] for m in rows['metadatas']))}
