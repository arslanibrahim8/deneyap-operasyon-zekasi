FROM python:3.11-slim

# uv: hizli paket yoneticisi
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

WORKDIR /uygulama

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    UV_PROJECT_ENVIRONMENT=/usr/local

# Bagimliliklari once kur: kod degisince katman yeniden kurulmaz
COPY pyproject.toml ./
RUN uv sync --no-install-project --group dev 2>/dev/null || uv pip install --system -r pyproject.toml

COPY . .

EXPOSE 8000
CMD ["uvicorn", "app.main:uygulama", "--host", "0.0.0.0", "--port", "8000"]
