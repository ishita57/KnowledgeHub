"""Gemini function-calling loop; deterministic decisions stay in Python."""
import json
from pydantic import ValidationError
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import HumanMessage, ToolMessage, SystemMessage
from src.tools.claims import get_claim_details
from src.tools.policy import lookup_policy_coverage
from src.tools.estimates import calculate_repair_estimate
from dotenv import load_dotenv
from pathlib import Path

load_dotenv(Path(__file__).resolve().parents[2] / ".env")
TOOLS = {f.__name__: f for f in (get_claim_details, lookup_policy_coverage, calculate_repair_estimate)}

# Explicit schemas tell Gemini when to use each tool.
DECLARATIONS = [
    {'name':'get_claim_details','description':'Always call first when a claim ID is provided. Retrieve stored claim facts; never invent them.',
     'parameters':{'type':'object','properties':{'claim_id':{'type':'string'}},'required':['claim_id']}},
    {'name':'lookup_policy_coverage','description':'Call after claim lookup when coverage or eligibility is asked. Python rules decide coverage.',
     'parameters':{'type':'object','properties':{'policy_number':{'type':'string'},'incident_date':{'type':'string'},'damage_type':{'type':'string'}},'required':['policy_number','incident_date','damage_type']}},
    {'name':'calculate_repair_estimate','description':'Call when the user requests an indicative repair estimate and damage, vehicle, severity are known.',
     'parameters':{'type':'object','properties':{'damage_type':{'type':'string'},'vehicle_type':{'type':'string'},'severity':{'type':'string'}},'required':['damage_type','vehicle_type','severity']}}
]

def review(question):
    model = ChatGoogleGenerativeAI(model='gemini-3.5-flash-lite').bind_tools(DECLARATIONS)
    messages = [SystemMessage(content='You are a motor claims assistant. Always use tools for claim facts, coverage and prices. Never invent data. Stop on CLAIM_NOT_FOUND. Label assessments preliminary.'), HumanMessage(content=question)]
    trace = []
    for _ in range(8):
        reply = model.invoke(messages)
        messages.append(reply)
        if not reply.tool_calls:
            return {'answer': reply.content, 'tool_trace': trace}
        for call in reply.tool_calls:
            name, args = call['name'], call['args']
            try:
                result = TOOLS[name](**args)
            except (ValidationError, TypeError, KeyError, ValueError) as exc:
                result = {'ok': False, 'error_code': 'VALIDATION_ERROR', 'message': str(exc)}
            trace.append({'tool': name, 'arguments': args, 'result': result})
            messages.append(ToolMessage(content=json.dumps(result), tool_call_id=call['id']))
            if result.get('error_code') == 'CLAIM_NOT_FOUND':
                return {'answer': 'Claim not found (CLAIM_NOT_FOUND). No claim details were invented.', 'tool_trace': trace}
    return {'answer': 'Tool-call limit reached; preliminary assessment unavailable.', 'tool_trace': trace}
