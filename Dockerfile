FROM python:3.13-slim-bookworm@sha256:f0fa218d5b06f9b9235024fa061cde2cb141f726de52134471053d2d9b5324a3

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    HF_HOME=/cache/huggingface \
    TOKENIZERS_PARALLELISM=false \
    DATA_ROOT=/workspace/data \
    RESULTS_DIR=/workspace/results/reproduction

RUN apt-get update \
    && apt-get install --no-install-recommends -y ca-certificates libgomp1 tar zstd \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /workspace

COPY requirements.lock ./
RUN python -m pip install --no-cache-dir pip==26.3 \
    && python -m pip install --no-cache-dir \
        --index-url https://download.pytorch.org/whl/cpu \
        torch==2.14.1 \
    && python -m pip install --no-cache-dir -r requirements.lock

COPY . .

RUN chmod +x scripts/download_arb_data.sh scripts/reproduce.sh \
    && mkdir -p /cache/huggingface /workspace/results/reproduction

CMD ["scripts/reproduce.sh", "test"]
