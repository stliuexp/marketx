import json
import pytest
from marketx.llm_client import LLMClient
from marketx.config import LLMConfig

class FakeClient(LLMClient):
    def __init__(self, responses, raises_first=0):
        self._responses = list(responses)
        self._raises_first = raises_first
        super().__init__(LLMConfig())
    def _chat(self, system, user):
        if self._raises_first > 0:
            self._raises_first -= 1
            raise ValueError("bad json")
        return self._responses.pop(0)

def test_extract_json_parses():
    c = FakeClient(['{"a": 1}'])
    assert c.extract_json("s", "u") == {"a": 1}

def test_extract_json_retries_on_bad_json():
    c = FakeClient(['{"a": 1}'], raises_first=1)  # cfg.json_retry 默认 2
    assert c.extract_json("s", "u") == {"a": 1}

def test_extract_json_gives_up_after_retries():
    c = FakeClient([], raises_first=99)
    with pytest.raises(RuntimeError):
        c.extract_json("s", "u")
