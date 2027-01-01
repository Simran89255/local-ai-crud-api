# Local AI-Powered CRUD API

A local REST API built with FastAPI, SQLite/SQLAlchemy and Ollama. The `/ai/ask` endpoint sends prompts to a locally running Llama model and stores question/answer history in SQLite.

## Requirements

- Linux (Ubuntu/Debian recommended) or macOS for development
- Python 3.10+
- Ollama installed and running
- Enough RAM/disk for the model you choose

## 1. Install Ollama and download a model

Install Ollama using the official instructions at https://ollama.com/download/linux, then:

```bash
ollama pull llama3.2
ollama run llama3.2
```

Exit the interactive prompt with `/bye`. Ollama's default API is `http://127.0.0.1:11434`.

## 2. Install the API

```bash
cd local-ai-crud
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

If you use another model, change `OLLAMA_MODEL` in `.env`.

## 3. Start the API

```bash
uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

Open http://127.0.0.1:8000/docs. SQLite database `local_ai.db` is created automatically on first startup.

## 4. Try the endpoints

Create a record:

```bash
curl -X POST http://127.0.0.1:8000/records/ \
  -H 'Content-Type: application/json' \
  -d '{"title":"First note","content":"This is stored in SQLite."}'
```

List records:

```bash
curl http://127.0.0.1:8000/records/
```

Get one record:

```bash
curl http://127.0.0.1:8000/records/1
```

Update:

```bash
curl -X PUT http://127.0.0.1:8000/records/1 \
  -H 'Content-Type: application/json' \
  -d '{"title":"Updated note","content":"Updated content."}'
```

Delete:

```bash
curl -X DELETE http://127.0.0.1:8000/records/1
```

Ask the local model (may take time on first request):

```bash
curl -X POST http://127.0.0.1:8000/ai/ask \
  -H 'Content-Type: application/json' \
  -d '{"question":"Explain REST APIs in simple terms."}'
```

Read saved AI history:

```bash
curl http://127.0.0.1:8000/ai/history
```

Health check:

```bash
curl http://127.0.0.1:8000/health
```

## 5. Run with systemd (Linux)

For a dedicated service account, create one and give it ownership of the app directory. Example:

```bash
sudo useradd --system --create-home --shell /usr/sbin/nologin localai
sudo mkdir -p /opt/local-ai-crud
sudo cp -a . /opt/local-ai-crud/
sudo chown -R localai:localai /opt/local-ai-crud
sudo -u localai python3 -m venv /opt/local-ai-crud/venv
sudo -u localai /opt/local-ai-crud/venv/bin/pip install -r /opt/local-ai-crud/requirements.txt
```

Make sure `.env` exists in `/opt/local-ai-crud`. Edit the service file if your install path or service user differs:

```bash
sudo cp deployment/local-ai-api.service /etc/systemd/system/local-ai-api.service
sudo nano /etc/systemd/system/local-ai-api.service
```

Set `User=localai` and `Group=localai` if using the example account above. Then:

```bash
sudo systemctl daemon-reload
sudo systemctl enable --now local-ai-api
sudo systemctl status local-ai-api
sudo journalctl -u local-ai-api -f
```

The provided service binds to `127.0.0.1` so it is not exposed directly to your network. For remote access, put it behind a properly configured reverse proxy and add authentication/TLS before exposing it.

## Troubleshooting

- **503 from `/ai/ask`:** run `sudo systemctl status ollama` and `ollama list`; ensure the model in `.env` is downloaded.
- **Connection refused:** check Ollama at `curl http://127.0.0.1:11434/api/tags`.
- **Port in use:** change the Uvicorn port and update your service/reverse proxy accordingly.
- **Permission denied for SQLite:** ensure the service user can write to the project directory (or configure `DATABASE_URL` to a writable absolute path).

## Notes

- This starter stores plain-text records and AI conversations. Do not submit secrets or sensitive personal data.
- There is no authentication by default. Keep the API bound to localhost unless you add authentication and TLS.
- `/health` reports API status and whether Ollama is reachable; it does not guarantee the configured model is present.
