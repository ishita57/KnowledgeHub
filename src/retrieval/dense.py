from src.ingestion.indexer import open_database

def dense_search(question, k=8, source_types=None):
    db = open_database()
    # Restrict candidates before similarity search.
    where = {'source_type': {'$in': source_types}} if source_types else None
    results = db.similarity_search(question, k=k, filter=where)
    return [{'id':f"{d.metadata['document_id']}-chunk-{d.metadata['chunk_index']}",
             'text':d.page_content, 'metadata':d.metadata} for d in results]

def search_knowledge(question):
    return open_database().similarity_search(question, k=3)  # Day 32 compatibility
