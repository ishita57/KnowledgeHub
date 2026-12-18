"""Checkpointed workflow"""
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import InMemorySaver
from src.workflow.day36 import AgentState, supervisor, routing_error
from src.agents.day36_agents import knowledge_agent, claims_agent, gemini_tool_agent

def build_graph():
    graph = StateGraph(AgentState)
    for name, fn in [('supervisor', supervisor), ('knowledge', knowledge_agent), ('claims', claims_agent), ('gemini_tool', gemini_tool_agent), ('error', routing_error)]:
        graph.add_node(name, fn)
    graph.add_edge(START, 'supervisor')
    graph.add_conditional_edges('supervisor', lambda s: s['route'], {name: name for name in ('knowledge', 'claims', 'gemini_tool', 'error')})
    for name in ('knowledge', 'claims', 'gemini_tool', 'error'):
        graph.add_edge(name, END)
    return graph.compile(checkpointer=InMemorySaver())

workflow = build_graph()

def run_checkpointed(question, thread_id, role='claims_officer'):
    if not question.strip():
        raise ValueError('Enter a question')
    config = {'configurable': {'thread_id': thread_id}}
    result = workflow.invoke({'question': question, 'role': role, 'session_id': thread_id}, config)
    return {'result': result, 'saved_state': workflow.get_state(config).values}

def get_saved_state(thread_id):
    return workflow.get_state({'configurable': {'thread_id': thread_id}}).values
