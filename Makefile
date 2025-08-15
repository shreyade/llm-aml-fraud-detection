.PHONY: seed api ui test pgvector-migrate docker

seed:
	python scripts/load_seed_data.py

api:
	uvicorn app.main:app --reload --port 8000

ui:
	streamlit run app/ui/app.py

test:
	pytest -q

pgvector-migrate:
	python scripts/migrate_pgvector.py

docker:
	docker build -t finguard .
	docker run -p 8000:8000 -p 8501:8501 finguard
