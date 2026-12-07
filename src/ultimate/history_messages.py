_roles = ('user', 'system', 'assistant')
_history = []

def add_message(role : str, content : str) -> None:
    if (role not in _roles) or (not isinstance(content, str) or (not content.strip())) :
        raise ValueError("role or content invalid.")
    else:
        _history.append({"role": role, "content": content})

def get_history() ->list :
    return _history[:]

def get_recent_messages(n : int) -> list :
   if n >= len(_history):
       return _history[:]
   elif n <= 0:
       return []
   else:
       return _history[-n:]

def clear_history():
    global _history
    _history = []