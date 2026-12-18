"""Gemini supervisor + three specialist agents in LangGraph."""
from typing import Literal, TypedDict
from pydantic import BaseModel
from langgraph.graph import StateGraph, START, END
from langchain_google_genai import ChatGoogleGenerativeAI
from pathlib import Path
from dotenv import load_dotenv
load_dotenv(Path(__file__).resolve().parents[2] / ".env")
from src.agents.day36_agents import knowledge_agent, claims_agent, gemini_tool_agent

class AgentState(TypedDict, total=False):
    question: str
    role: str
    session_id: str
    route: str
    answer: str
    citations: list
    tool_trace: list
    agent_used: str

class Route(BaseModel):
    agent: Literal['knowledge', 'claims', 'gemini_tool']

def supervisor(state: AgentState):
    prompt = ('Choose exactly one agent. knowledge: insurance document questions requiring RAG and citations. '
              'claims: claim status or coverage questions using a claim ID. '
              'gemini_tool: requests for a repair estimate or full claim assessment with multiple tools. '
              f"Question: {state['question']}")
    try:
        model = ChatGoogleGenerativeAI(model='gemini-3.5-flash-lite').with_structured_output(Route)
        return {'route': model.invoke(prompt).agent}
    except Exception:
        # Safe, explicit failure; do not guess a route when Gemini is unavailable.
        return {'route': 'error'}

def choose(state: AgentState):
    return state['route']

def routing_error(state: AgentState):
    return {'answer': 'Supervisor unavailable. Please retry.', 'agent_used': 'error'}

def build_graph():
    graph = StateGraph(AgentState)
    for name, fn in [('supervisor', supervisor), ('knowledge', knowledge_agent),
                     ('claims', claims_agent), ('gemini_tool', gemini_tool_agent), ('error', routing_error)]:
        graph.add_node(name, fn)
    graph.add_edge(START, 'supervisor')
    graph.add_conditional_edges('supervisor', choose, {x:x for x in ['knowledge','claims','gemini_tool','error']})
    for name in ['knowledge','claims','gemini_tool','error']:
        graph.add_edge(name, END)
    return graph.compile()

workflow = build_graph()

def run_workflow(question, role='claims_officer', session_id='day36'):
    return workflow.invoke({'question': question, 'role': role, 'session_id': session_id})
