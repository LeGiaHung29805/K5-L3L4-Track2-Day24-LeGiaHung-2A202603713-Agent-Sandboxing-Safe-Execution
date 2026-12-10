FROM node:22-bookworm-slim
RUN apt-get update \
    && apt-get install -y --no-install-recommends python3 bubblewrap socat ripgrep \
    && rm -rf /var/lib/apt/lists/* \
    && npm install --global @anthropic-ai/sandbox-runtime@0.0.83 \
    && srt --version
WORKDIR /lab
