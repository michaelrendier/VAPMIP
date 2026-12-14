#!/bin/bash
# round 2: the four representations, one after the other (PREREG_2_constructors.md)
cd "$(dirname "$0")"
for r in words content_words classes content_classes; do
  echo "=== $r $(date +%T)"; ~/Projects/ThePlace/VAPMIP/.venv/bin/python -u typical_steps.py --rep=$r > run_$r.log 2>&1
  echo "done $r $(date +%T) exit"
done
