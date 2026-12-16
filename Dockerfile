FROM node:24-bookworm-slim AS frontend
WORKDIR /frontend
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci
COPY frontend/ ./
RUN npm run build

FROM python:3.14-slim-bookworm AS application
WORKDIR /app
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=/app/backend:/app \
    CV_ENABLED=false NLP_ENABLED=false FRONTEND_DIST_PATH=/app/frontend/dist PORT=10000
COPY backend/requirements-core.txt /app/backend/requirements-core.txt
RUN pip install --no-cache-dir -r /app/backend/requirements-core.txt
COPY backend/app /app/backend/app
COPY backend/data/gis/processed /app/backend/data/gis/processed
COPY backend/data/gis/CVKI_Modinagar_Road_Jurisdiction_FINAL.xlsx backend/data/gis/CVKI_Muradnagar_Road_Jurisdiction_FINAL.xlsx /app/backend/data/gis/
COPY --from=frontend /frontend/dist /app/frontend/dist
RUN useradd --system --uid 10001 appuser && install -d -o 10001 /app/backend/data/models
USER 10001
EXPOSE 10000
CMD ["sh", "-c", "exec uvicorn app.main:app --host 0.0.0.0 --port \"$PORT\""]
