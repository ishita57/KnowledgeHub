import json
from src.config.settings import DATA
from src.ingestion.metadata import validate_metadata
from langchain_core.documents import Document

def test_19_metadata_records():
    records=json.loads((DATA/'metadata/document_metadata.json').read_text())
    assert len(records)==19

def test_missing_date_rejected():
    d=Document(page_content='Example',metadata={'document_id':'POL-001','source_type':'policy',
      'title':'Example','version':'1','department':'claims','access_level':'shared'})
    valid,errors,warnings=validate_metadata([d])
    assert valid and not errors and warnings
