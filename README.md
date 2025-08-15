# FinGuard AI

FinGuard AI is an end-to-end reference implementation for a fraud detection and compliance assistant that uses large language models, vector search, and machine learning. The project demonstrates practical patterns for fintech teams: a hybrid detection pipeline, explainable narratives, optional pgvector-backed similarity search, and grounded Q&A. It exposes a clear API and two user interfaces suitable for demonstrations and evaluations.

## Key capabilities
- Hybrid detection that combines natural language rules, IsolationForest anomaly scores, and embedding similarity to known patterns.
- Retrieval-augmented Q&A grounded in the current transaction set. OpenAI usage is optional.
- Two interfaces: a Streamlit analyst dashboard and a Gradio demo UI.
- Storage options include SQLite for local runs and Postgres with pgvector for vector search in a production-like setup.
- Data utilities include a synthetic seeder for repeatable demos and a Kaggle CSV loader for common public datasets.

## Architecture overview
1. Ingest transactions into SQL via SQLAlchemy (SQLite or Postgres).
2. Build features and text embeddings using sentence-transformers or TF‑IDF.
3. Apply rules, anomaly detection, and similarity scoring, then aggregate into a final flag.
4. Serve APIs with FastAPI for transactions, search, compliance checks, and Q&A.
5. Provide Streamlit and Gradio interfaces for analysts and stakeholders.

## Quick start (SQLite)
```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python scripts/load_seed_data.py
uvicorn app.main:app --reload --port 8000
# new terminal
streamlit run app/ui/app.py
# or
python app/ui/gradio_app.py
```
Streamlit runs on http://localhost:8501. The API runs on http://localhost:8000.

## Postgres and pgvector (optional)
Use this option when you want server-side vector search.
```bash
docker compose -f docker-compose.pgvector.yml up --build
```
Set these values in .env:
```
DATABASE_URL=postgresql+psycopg://postgres:postgres@localhost:5432/finguard
VECTOR_BACKEND=pgvector
PGVECTOR_URL=postgresql+psycopg://postgres:postgres@localhost:5432/finguard
```
Then load data and backfill embeddings:
```bash
python scripts/load_seed_data.py
python scripts/migrate_pgvector.py
```

## API overview
- GET /transactions?days=30&flagged=true|false
- POST /flag/run
- GET /search?q=...&k=10
- GET /compliance/nl-rule-check?text=...
- GET /chat/qa?query=...

## Configuration
Environment variables are read from .env.
- OPENAI_API_KEY: optional, enables grounded answers in Q&A.
- EMBEDDINGS_BACKEND: sentence or tfidf. Default is sentence.
- DATABASE_URL: SQLAlchemy URL. Default is a local SQLite file.
- VECTOR_BACKEND: memory or pgvector.
- PGVECTOR_URL: Postgres connection string when using pgvector.

## Project structure
- app/: FastAPI app, models, services, and AI modules.
- app/ui/: Streamlit and Gradio interfaces.
- scripts/: data seeding, Kaggle loader, and pgvector migration.
- tests/: unit tests exercised by CI.
- data/: small seeds and pattern snippets.
- docs/: overview deck for quick context.
- notebooks/: a short walkthrough notebook.

## Development and testing
Run tests and an API smoke check locally:
```bash
pytest -q
uvicorn app.main:app --port 8000 & sleep 5 && curl -f http://localhost:8000/docs
```
The repository includes a GitHub Actions workflow that installs dependencies, runs tests, and performs a smoke check on every push and pull request.

## Security and compliance notes
This repository is intended for demonstration purposes and includes simplified logic for rules, anomaly detection, and narratives. It is not a production AML or fraud platform and does not implement a full control framework, data retention policy, or regulatory reporting workflow. Use caution with real data and follow your organization’s policies.

## Roadmap
- Graph features such as entity linkage and community detection.
- Role-based access control and multi-tenant configuration.
- Monitoring, drift checks, and scheduled re-scoring.
- Streaming ingestion using Kafka or similar.

## License
MIT License. See LICENSE for details.
