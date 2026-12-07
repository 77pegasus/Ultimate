_roles = ('user', 'sys')
_history = []

def add_message(role : str, content : str) -> None:
    if role in _roles and content:
        _history.append((role, content))

def get_history() ->list :
    return _history

def get_recent_messages(n : int) -> list :
    return _history[-n:]

def clear_history():
    global _history
    _history = []