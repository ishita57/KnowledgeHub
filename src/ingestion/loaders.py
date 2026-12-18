import json
from pathlib import Path
from langchain_community.document_loaders import PyPDFLoader
from src.config.settings import DATA

def load_documents():
    records = json.loads((DATA / 'metadata/document_metadata.json').read_text())
    docs, errors = [], []
    for record in records:
        path = DATA / record['file_pdf']
        try:
            pages = PyPDFLoader(str(path)).load()
            if not any(page.page_content.strip() for page in pages):
                raise ValueError('Empty PDF')
            for page in pages:
                if page.page_content.strip():
                    page.metadata.update({k:v for k,v in record.items() if v is not None and not k.startswith('file_')})
                    page.metadata['source'] = str(path)
                    page.metadata['page'] = page.metadata.get('page',0) + 1
                    docs.append(page)
        except Exception as e:
            errors.append(f'{path.name}: {e}')
    return docs, errors
