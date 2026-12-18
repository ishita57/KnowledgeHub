# Small in-memory session history (cleared when the app restarts).
from collections import defaultdict
history = defaultdict(list)

def add_message(session_id, role, text):
    history[session_id].append({'role':role,'text':text})
    history[session_id] = history[session_id][-6:]

def get_history(session_id):
    return list(history.get(session_id,[]))
