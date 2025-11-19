from dataclasses import dataclass, field
from typing import Dict, Optional

@dataclass
class RequestData:
    method: str
    url: str
    params: Dict[str, str] = field(default_factory=dict)
    headers: Dict[str, str] = field(default_factory=dict)
    body: str = ''

@dataclass
class ResponseData:
    status_code: Optional[int] = None
    headers: Dict[str, str] = field(default_factory=dict)
    body: str = ''
    error: Optional[str] = None