#!/bin/bash
# Start the isolated classic DEVELOPMENT backend for MiroFish-Design-Dev on 127.0.0.1:5021.
# Storage: backend/uploads (dev). Graph DB: dev Neo4j container mirofish-sim-neo4j (:17687).
# Production (:5001, mirofish-neo4j :7687, ~/MiroFish-Offline) is never used.
set -e
HERE="$(cd "$(dirname "$0")" && pwd)"; BACKEND="$(dirname "$HERE")"
docker start mirofish-sim-neo4j >/dev/null
for i in $(seq 1 40); do (echo > /dev/tcp/127.0.0.1/17687) 2>/dev/null && break; sleep 2; done
PY="${CLASSIC_DEV_PYTHON:-$BACKEND/.venv-classic-dev/bin/python}"
cd "$BACKEND"
export MIROFISH_ENV_FILE="$HERE/classic-dev.env" FLASK_PORT=5021 FLASK_HOST=127.0.0.1 FLASK_DEBUG=false
exec "$PY" run.py
