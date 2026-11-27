#!/bin/bash
# Start every DEVELOPMENT service MiroFish-Design-Dev needs (idempotent; skips ports already in use).
#   :5003  validation/labs API (run_validation.py, stdlib)      → /api/validation (root journey, labs, diagnostics)
#   :5021  isolated classic backend (dev-classic/start.sh)       → /api (classic workflow; dev Neo4j :17687)
#   :3001  Vite dev frontend
# Production (:3000/:5001, ~/MiroFish-Offline, mirofish-neo4j) is never started, stopped or contacted.
set -u
B="$(cd "$(dirname "$0")" && pwd)"; L="$B/logs"; mkdir -p "$L"
up(){ (echo > /dev/tcp/127.0.0.1/$1) 2>/dev/null; }
up 5003 || { (cd "$B" && nohup python3 run_validation.py > "$L/validation-5003.log" 2>&1 &); echo "started :5003"; }
up 5021 || { nohup "$B/dev-classic/start.sh" > "$L/classic-dev-backend.log" 2>&1 & echo "started :5021"; }
up 3001 || { (cd "$B/../frontend" && nohup npx vite --host --port 3001 > "$L/vite-3001.log" 2>&1 &); echo "started :3001"; }
sleep 2; for p in 5003 5021 3001; do up $p && echo ":$p up" || echo ":$p starting (see $L)"; done
