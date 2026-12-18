"""Three specialists"""
import re
from src.rag.chain import ask_question
from src.tools.claims import get_claim_details
from src.tools.policy import lookup_policy_coverage
from src.agents.claim_assistant import review

def knowledge_agent(state):
    result = ask_question(state['question'], method='hybrid', role=state.get('role', 'claims_officer'), session_id=state.get('session_id', 'day36'))
    return {'answer': result['answer'], 'citations': result['citations'], 'agent_used': 'knowledge'}

def claims_agent(state):
    match = re.search(r'\bclm[\s-]*(\d+)\b', state['question'], re.I)
    if not match:
        return {'answer': 'Please provide a claim ID.', 'agent_used': 'claims'}
    claim = get_claim_details('CLM-' + match.group(1))
    if not claim['ok']:
        return {'answer': 'CLAIM_NOT_FOUND', 'agent_used': 'claims'}
    coverage = lookup_policy_coverage(claim['policy_number'], claim['incident_date'], claim['damage_type'])
    return {'answer': f"{claim['claim_id']}: status {claim['claim_status']}; coverage {coverage['coverage_result']} (preliminary).", 'agent_used': 'claims'}

def gemini_tool_agent(state):
    result = review(state['question'])
    answer = result['answer']
    if isinstance(answer, list):
        answer = '\n'.join(block.get('text', '') for block in answer if isinstance(block, dict))
    return {'answer': str(answer), 'tool_trace': result['tool_trace'], 'agent_used': 'gemini_tool'}
