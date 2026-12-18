from collections import Counter
from langchain_text_splitters import RecursiveCharacterTextSplitter

def chunk_documents(docs, size=900):
    chunks = RecursiveCharacterTextSplitter(chunk_size=size, chunk_overlap=100).split_documents(docs)
    count = Counter()
    for chunk in chunks:
        key = chunk.metadata['document_id']
        chunk.metadata['chunk_index'] = count[key]
        count[key] += 1
    return chunks
