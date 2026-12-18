from datetime import date

def validate_metadata(docs):
    valid, errors, warnings = [], [], []
    for doc in docs:
        m = doc.metadata
        required = ['document_id','source_type','title','version','department','access_level']
        missing = [key for key in required if not m.get(key)]
        if missing:
            errors.append(f"{m.get('source')}: missing {missing}")
            continue
        field = 'created_date' if m['source_type']=='historical_claim' else 'effective_date'
        if not m.get(field):
            warnings.append(f"{m['document_id']}: missing {field}")
        else:
            try: date.fromisoformat(m[field])
            except ValueError:
                errors.append(f"{m['document_id']}: invalid {field}")
                continue
        doc.page_content = ' '.join(doc.page_content.split())    #removes unnecessary whitespace
        valid.append(doc)
    return valid, errors, warnings
