FROM python:3.11-slim AS base

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

ARG INSTALL_ML_EXTRAS=false

RUN apt-get update \ 
    && apt-get install --no-install-recommends -y build-essential \ 
    && rm -rf /var/lib/apt/lists/*

COPY backend/requirements.txt ./requirements.txt
COPY backend/requirements-ml.txt ./requirements-ml.txt
RUN pip install --no-cache-dir -r requirements.txt \ 
    && if [ "$INSTALL_ML_EXTRAS" = "true" ]; then pip install --no-cache-dir -r requirements-ml.txt; fi \ 
    && rm requirements-ml.txt

COPY backend/app ./app
COPY backend/.env ./

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
