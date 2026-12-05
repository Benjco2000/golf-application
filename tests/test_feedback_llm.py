import sys
import types

from pipeline import feedback


def test_openai_call_converts_images(monkeypatch):
    captured = {}

    class FakeCompletions:
        def create(self, **kw):
            captured.update(kw)
            msg = types.SimpleNamespace(content="## Résumé\nok")
            return types.SimpleNamespace(choices=[types.SimpleNamespace(message=msg)])

    class FakeOpenAI:
        def __init__(self):
            self.chat = types.SimpleNamespace(completions=FakeCompletions())

    monkeypatch.setitem(sys.modules, "openai", types.SimpleNamespace(OpenAI=FakeOpenAI))
    messages = [{"role": "user", "content": [
        {"type": "image", "source": {"type": "base64", "media_type": "image/jpeg", "data": "QUJD"}},
        {"type": "text", "text": "hello"}]}]
    out = feedback.call_llm("sys", messages, "openai", model="gpt-test")
    assert out.startswith("## Résumé")
    assert captured["model"] == "gpt-test"
    assert captured["messages"][0] == {"role": "system", "content": "sys"}
    parts = captured["messages"][1]["content"]
    assert parts[0] == {"type": "image_url", "image_url": {"url": "data:image/jpeg;base64,QUJD"}}
    assert parts[1] == {"type": "text", "text": "hello"}


def test_resolve_provider(monkeypatch):
    monkeypatch.delenv("GOLF_LLM_PROVIDER", raising=False)
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    monkeypatch.setenv("OPENAI_API_KEY", "x")
    assert feedback.resolve_provider() == "openai"
