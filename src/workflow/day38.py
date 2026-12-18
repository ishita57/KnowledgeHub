"""LangChain callbacks for multi-agent workflow."""
from langchain_core.callbacks import BaseCallbackHandler
from src.workflow.day36 import workflow

class SimpleCallback(BaseCallbackHandler):
    def __init__(self):
        self.events = []

    def on_llm_start(self, serialized, prompts, **kwargs):
        self.events.append('LLM started')

    def on_chat_model_start(self, serialized, messages, **kwargs):
        self.events.append('Chat model started')

    def on_llm_end(self, response, **kwargs):
        self.events.append('LLM finished')

    def on_llm_error(self, error, **kwargs):
        self.events.append('LLM error')

    def on_tool_start(self, serialized, input_str, **kwargs):
        self.events.append('Tool started')

    def on_tool_end(self, output, **kwargs):
        self.events.append('Tool finished')

    def on_chain_start(self, serialized, inputs, **kwargs):
        self.events.append('Chain started')

    def on_chain_end(self, outputs, **kwargs):
        self.events.append('Chain finished')

def run_with_callbacks(question, role='claims_officer'):
    if not question.strip():
        raise ValueError('Enter a question')
    callback = SimpleCallback()
    result = workflow.invoke({'question': question, 'role': role, 'session_id': 'day38'}, config={'callbacks': [callback]})
    return {'answer': result.get('answer', ''), 'agent_used': result.get('agent_used'),
            'citations': result.get('citations', []), 'events': callback.events}
