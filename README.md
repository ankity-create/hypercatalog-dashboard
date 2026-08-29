# HyperCatalog Dashboard

GitHub-ready starter for a Hyperpure kitchen-appliance catalog workflow.

## What is included
- Next.js dashboard UI
- Catalog Builder: import CSV/XLSX, edit product records, export CSV
- Image Studio: batch upload, proportional fit into exactly 500x500 px, ZIP download
- FastAPI backend for health, catalog normalization, and image processing
- Clear integration point for AI brochure/PDF extraction in the next phase
- Docker Compose for local development

## Run with Docker
```bash
docker compose up --build
```
Then open http://localhost:3000

## Local development
Frontend:
```bash
cd frontend
npm install
npm run dev
```
Backend:
```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

## Roadmap
1. PDF brochure ingestion + AI extraction
2. Product/image matching
3. Hyperpure template profiles by category
4. PostgreSQL persistence + authentication
5. AI validation and missing-spec flags
