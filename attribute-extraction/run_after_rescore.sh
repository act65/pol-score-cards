#!/bin/sh
# Start a bounded extraction burst once the blind re-score has finished.
#
#   run_after_rescore.sh <hours> <stages>
#
# Why wait: the subscription CLI stalls above ~2 concurrent sessions, and the
# re-score (nz-rescore-eval) already uses 2. Why <hours> from the START, not a
# clock deadline: the start time depends on when the re-score ends, and the
# owner budgets the night in hours of quota.
HOURS="${1:-4}"
STAGES="${2:-windows,recover_main,recover_calibration}"
while systemctl --user is-active -q nz-rescore-eval; do
    sleep 60
done
DEADLINE="$(date -d "+${HOURS} hours" "+%Y-%m-%d %H:%M")"
echo "re-score finished; extraction burst until ${DEADLINE} (${HOURS}h)"
exec /home/act65/miniconda3/bin/python tonight.py burst --until "${DEADLINE}" --stages "${STAGES}"
