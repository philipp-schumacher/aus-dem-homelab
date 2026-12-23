# Codex mit dem Skript in einem Container, ohne Zugriff auf deine Dateien.
# Bauen, im Ordner zweitmeinung/:  docker build -t zweitmeinung -f container/Dockerfile .
FROM node:22-slim
RUN apt-get update && apt-get install -y --no-install-recommends python3 curl ca-certificates && rm -rf /var/lib/apt/lists/* \
 && npm install -g @openai/codex
COPY --chmod=755 zweitmeinung.sh /opt/zweitmeinung/
RUN mkdir -p /home/node/.codex && chown node:node /home/node/.codex
USER node
ENTRYPOINT ["/opt/zweitmeinung/zweitmeinung.sh"]
