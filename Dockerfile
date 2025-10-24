# --- Frontend build stage
FROM node:18-alpine AS fe
WORKDIR /fe
COPY frontend ./frontend
WORKDIR /fe/frontend
RUN npm ci && npm run build

# --- Backend stage
FROM python:3.10-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app ./app
COPY README.md ./
COPY .env.example ./
COPY data ./data
COPY --from=fe /fe/dist ./frontend/dist
EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
