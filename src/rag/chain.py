import re
from langchain_google_genai import ChatGoogleGenerativeAI
from src.retrieval.retriever import retrieve
from src.memory.session import add_message, get_history

def ask_question(question, method='hybrid', top_k=5, source_types=None,
                 session_id=None, role=None):
    if role not in ('claims_officer','claims_reviewer'):
        return {'answer':'Access denied.','citations':[],'retrieved_chunks':[], 'abstained':True}
    if not question.strip():
        return {'answer':'Please enter a question.','citations':[],'retrieved_chunks':[], 'abstained':True}
    previous = get_history(session_id) if session_id else []
    # Use recent questions to retain context; no LLM query rewriting.
    recent = ' '.join(m['text'] for m in previous[-4:] if m['role']=='user')
    search_query = (recent + ' ' + question).strip()
    docs = retrieve(search_query,method,top_k,source_types,role)
    if not docs:
        return {'answer':'I do not know based on the documents.','citations':[],
                'retrieved_chunks':[],'abstained':True}
    context = '\n\n'.join(f'[{i}] {d["metadata"].get("source_type")} | {d["metadata"].get("document_id")} | page {d["metadata"].get("page")}\n{d["text"]}' for i,d in enumerate(docs,1))
    prompt = f"""Answer ONLY from these passages. Cite supporting passages as [1], [2], etc.
If unsupported, say: I do not know based on the documents.
Historical claims are examples, not policy rules. For coverage questions cite policies.
Do not invent claim facts. Prior conversation: {previous[-4:]}
Passages:\n{context}\nQuestion: {question}"""
    response = ChatGoogleGenerativeAI(model='gemini-3.5-flash-lite').invoke(prompt)
    answer = response.text
    answer = re.sub(r'\[([\d,\s]+)\]',
    lambda m: ''.join(f'[{n.strip()}]' for n in m.group(1).split(',')),answer)
    cited = sorted({int(i) for i in re.findall(r'\[(\d+)\]',answer) if 1 <= int(i) <= len(docs)})
    abstained = not cited or 'i do not know based on the documents' in answer.lower()
    citations = [{'document_id':docs[i-1]['metadata'].get('document_id'),
                  'page':docs[i-1]['metadata'].get('page'),'chunk_id':docs[i-1]['id']} for i in cited] if not abstained else []
    if abstained: answer = 'I do not know based on the documents.'
    if session_id:
        add_message(session_id,'user',question)
        add_message(session_id,'assistant',answer)
    return {'answer':answer,'citations':citations,'retrieved_chunks':docs,
            'abstained':abstained}
