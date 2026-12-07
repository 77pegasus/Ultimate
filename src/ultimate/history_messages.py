import json
from pathlib import Path
from warnings import catch_warnings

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

def save_history(path: Path):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path,'w', encoding='utf-8') as f:
        json.dump(_history, f, ensure_ascii=False, indent=4)


def load_history(path: Path) -> list :
    # 用户无历史记录
    if not path.exists():
        return []
    global _history
    try:
        with open(path, 'r', encoding='utf-8') as f:
            _history = json.load(f)
            return _history
    except json.decoder.JSONDecodeError:
        print("Invalid json file.")
        _history = []
        raise



