# Stage 1: Builder
FROM python:3.11-slim AS builder
WORKDIR /install
COPY requirements.txt .
RUN pip install --no-cache-dir --prefix=/install/deps -r requirements.txt

# Stage 2: Final Lightweight Image
FROM python:3.11-slim
WORKDIR /app
COPY --from=builder /install/deps /usr/local
COPY app.py .

ENV APP_VERSION=v1
EXPOSE 5000
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "app:app"]
