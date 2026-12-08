FROM python:3.12-slim-bookworm
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
RUN apt-get update && apt-get install -y --no-install-recommends \
    bash git curl wget ca-certificates build-essential procps coreutils findutils \
    util-linux file tree unzip zip tar xz-utils bzip2 gzip jq nano vim-tiny \
    openssh-client dnsutils iproute2 net-tools && \
    rm -rf /var/lib/apt/lists/*
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
RUN useradd --create-home --uid 10001 appuser && \
    mkdir -p /var/data/workspaces && chown -R appuser:appuser /var/data /app
USER appuser
EXPOSE 10000
CMD ["sh", "-c", "uvicorn backend.main:app --host 0.0.0.0 --port ${PORT:-10000}"]