# A missing/unknown role cannot access any documents.
ACCESS = {
    'claims_officer': ['shared','claims_officer'],
    'claims_reviewer': ['shared','claims_officer','claims_reviewer']
}

def allowed(metadata, role):
    return metadata.get('access_level') in ACCESS.get(role, [])
