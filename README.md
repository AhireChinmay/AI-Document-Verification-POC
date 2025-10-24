# Chatzy AI Document Verification POC

Production-ready POC: FastAPI backend + React/Tailwind frontend. Extracts OCR with Google Vision (API key), structures entities via OpenAI, validates across 7 rules, and shows a polished dashboard with OCR previews.

## Quickstart
1) Prereqs: Python 3.10+, Node 18+, Docker (optional).
2) Keys: cp .env.example .env; fill VISION_API_KEY and OPENAI_API_KEY.
3) Install:
   make setup
   make build
4) Run backend:
   make run
5) Open UI:
   http://localhost:8000/static/index.html

## API
- POST /api/process_person/{person_id}
- POST /api/process_all
- GET  /api/ocr_dump_list/{person_id}
- GET  /api/ocr_dump/{person_id}/{doc_stub}

## Data
Place files like:
data/P001/P001_government_id.png
data/P001/P001_bank_statement.png
data/P001/P001_employment_letter.png
(Repeat P002...P010; jpg/jpeg also supported.)

## Deploy with Docker
make docker

## Notes
- OCR dumps: data_ocr/PXXX/*.txt
- If UI shows 404s from /static, rebuild frontend (npm run build) and ensure absolute /api paths.
- CORS enabled for dev; restrict origins in production.
