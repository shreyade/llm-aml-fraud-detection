import os
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./finguard.db")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
EMBEDDINGS_BACKEND = os.getenv("EMBEDDINGS_BACKEND", "sentence")  # sentence | tfidf
VECTOR_BACKEND = os.getenv("VECTOR_BACKEND", "memory")  # memory | pgvector
PGVECTOR_URL = os.getenv("PGVECTOR_URL")

HIGH_RISK_COUNTRIES = {"IR", "KP", "SY", "RU"}
HIGH_RISK_MCC = {"6211", "4829"}
STRUCTURING_THRESHOLD = 10000
STRUCTURING_WINDOW_DAYS = 7
