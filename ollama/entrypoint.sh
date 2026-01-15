#!/bin/sh
set -eu

# Expect OLLAMA_MODEL from env (e.g. llama3.2:3b)
OLLAMA_MODEL="${OLLAMA_MODEL:-}"

log() {
  # date -Iseconds isn't guaranteed everywhere
  TS="$(date 2>/dev/null || true)"
  echo "${TS} $*"
}

# Start the server in background (keep logs visible)
ollama serve &
PID="$!"

cleanup() {
  kill "$PID" 2>/dev/null || true
}
trap cleanup INT TERM

log "Waiting for Ollama to become ready..."
i=0
until ollama list >/dev/null 2>&1; do
  i=$((i + 1))
  if [ "$i" -ge 120 ]; then
    log "ERROR: Ollama did not become ready in time."
    exit 1
  fi
  sleep 1
done

if [ -z "$OLLAMA_MODEL" ]; then
  log "OLLAMA_MODEL is empty; skipping model pull."
else
  if ollama show "$OLLAMA_MODEL" >/dev/null 2>&1; then
    log "Model already present: $OLLAMA_MODEL"
  else
    log "Pulling model: $OLLAMA_MODEL"
    # This prints progress to logs
    ollama pull "$OLLAMA_MODEL"
    log "Model pull complete: $OLLAMA_MODEL"
  fi
fi

# Keep the server running
wait "$PID"
