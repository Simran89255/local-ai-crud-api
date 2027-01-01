import os
import requests

OLLAMA_URL = os.getenv("OLLAMA_URL", "http://127.0.0.1:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3.2")
OLLAMA_TIMEOUT = int(os.getenv("OLLAMA_TIMEOUT", "180"))

class OllamaError(RuntimeError):
    pass

def ask_ollama(question: str) -> str:
    try:
        response = requests.post(
            f"{OLLAMA_URL.rstrip('/')}/api/generate",
            json={
                "model": OLLAMA_MODEL,
                "prompt": question,
                "stream": False,
                "options": {"temperature": 0.7},
            },
            timeout=OLLAMA_TIMEOUT,
        )
        response.raise_for_status()
        answer = response.json().get("response", "").strip()
        if not answer:
            raise OllamaError("Ollama returned an empty response.")
        return answer
    except requests.Timeout as exc:
        raise OllamaError("Ollama timed out. Try again or increase OLLAMA_TIMEOUT.") from exc
    except requests.ConnectionError as exc:
        raise OllamaError("Cannot connect to Ollama. Check that the Ollama service is running.") from exc
    except requests.HTTPError as exc:
        detail = exc.response.text[:500] if exc.response is not None else str(exc)
        raise OllamaError(f"Ollama returned an HTTP error: {detail}") from exc
    except ValueError as exc:
        raise OllamaError("Ollama returned invalid JSON.") from exc
