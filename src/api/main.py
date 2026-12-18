from fastapi import FastAPI
from pydantic import BaseModel
from src.rag.chain import ask_question

app = FastAPI(title='KnowledgeHub (local demo)')
class Question(BaseModel):
    question: str

@app.post('/knowledge/query')
def query(q: Question):
    # Demo role only. Replace with server-authenticated identity before deployment.
    return ask_question(q.question, role='claims_officer')
