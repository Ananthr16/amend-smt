#!/bin/bash
# Usage: ./keep_running.sh NAME STEPS     e.g. ./keep_running.sh run2 100
# Keeps the Mac awake, runs training, and if it crashes restarts from the newest saved checkpoint (up to 6 tries).
cd "$(dirname "$0")" || exit 1
NAME="${1:?give a run name}"; STEPS="${2:-100}"; shift 2
EXTRA="$@"
RUN="runs/$NAME"
for attempt in 1 2 3 4 5 6; do
  if [ -f "$RUN/checkpoint_final.json" ]; then echo "Run $NAME already finished."; break; fi
  # newest checkpoint_stepNNN.json -> "STEP STATE_PATH" (also drops log rows after that step)
  RES=$(.venv/bin/python - "$RUN" <<'PY'
import sys, glob, json, os
run = sys.argv[1]
cks = sorted(glob.glob(os.path.join(run, "checkpoint_step*.json")))
if not cks: sys.exit(0)
ck = json.load(open(cks[-1])); step = ck["step"]
for fn in ("steps.jsonl", "dev.jsonl"):
    p = os.path.join(run, fn)
    if os.path.exists(p):
        keep = [l for l in open(p) if l.strip() and json.loads(l)["step"] <= step]
        open(p, "w").writelines(keep)
print(step, ck["state"])
PY
)
  if [ -n "$RES" ]; then
    set -- $RES
    echo "Attempt $attempt: resuming $NAME from step $1"
    caffeinate -dims .venv/bin/python train_grpo.py train --name "$NAME" --steps "$STEPS" --dev-every 10 --save-every 10 --resume "$2" --start-step "$1" $EXTRA
  else
    echo "Attempt $attempt: starting $NAME from scratch"
    caffeinate -dims .venv/bin/python train_grpo.py train --name "$NAME" --steps "$STEPS" --dev-every 10 --save-every 10 $EXTRA
  fi
  [ -f "$RUN/checkpoint_final.json" ] && { echo "Finished."; break; }
  echo "Run stopped before finishing; waiting 60 s then retrying..."; sleep 60
done
