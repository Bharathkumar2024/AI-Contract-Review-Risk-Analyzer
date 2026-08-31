from src import llm_client


def test_ollama_generation_uses_configured_model(monkeypatch):
    captured = {}

    class Response:
        status_code = 200
        text = ""

        @staticmethod
        def json():
            return {"response": "grounded answer"}

    def fake_post(url, json, timeout):
        captured.update({"url": url, "json": json, "timeout": timeout})
        return Response()

    monkeypatch.setattr(llm_client, "LLM_PROVIDER", "ollama")
    monkeypatch.setattr(llm_client, "requests", type("Requests", (), {"post": staticmethod(fake_post)}))

    assert llm_client.generate_text("context") == "grounded answer"
    assert captured["json"]["model"] == llm_client.OLLAMA_MODEL
    assert captured["json"]["stream"] is False
