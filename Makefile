.PHONY: setup backend frontend build run docker

setup:
	python -m venv venv && ./venv/Scripts/pip install --upgrade pip || true
	./venv/Scripts/pip install -r requirements.txt

backend:
	./venv/Scripts/uvicorn app.main:app --reload

frontend:
	cd frontend && npm install && npm run dev

build:
	cd frontend && npm install && npm run build

run:
	./venv/Scripts/uvicorn app.main:app --host 0.0.0.0 --port 8000

docker:
	docker build -t chatzy-poc . && docker run --rm -p 8000:8000 -v ${PWD}/data:/app/data -v ${PWD}/data_ocr:/app/data_ocr chatzy-poc
