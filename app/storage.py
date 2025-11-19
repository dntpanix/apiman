import json
from pathlib import Path
from typing import Dict
from .models import RequestData

STORAGE_FILE = Path.home() / '.postman_proto_saved.json'


def save_collection(collection: Dict[str, RequestData], path: Path = STORAGE_FILE):
    """
    Зберігає колекцію у JSON. RequestData серіалізується у простий dict.
    """
    serializable = {}
    for name, req in collection.items():
        serializable[name] = {
            'method': req.method,
            'url': req.url,
            'params': req.params,
            'headers': req.headers,
            'body': req.body,
        }
    path.write_text(json.dumps(serializable, indent=2), encoding='utf-8')


def load_collection(path: Path = STORAGE_FILE) -> Dict[str, RequestData]:
    if not path.exists():
        return {}
    raw = json.loads(path.read_text(encoding='utf-8'))
    out = {}
    for name, data in raw.items():
        out[name] = RequestData(
            method=data.get('method', 'GET'),
            url=data.get('url', ''),
            params=data.get('params', {}),
            headers=data.get('headers', {}),
            body=data.get('body', ''),
        )
    return out