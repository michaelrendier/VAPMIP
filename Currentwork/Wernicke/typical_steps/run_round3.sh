#!/bin/bash
# round 3 (PREREG_3_connectors_kept.md): the matched-step connector models, then the order-2 and order-3 class chains through the round-1 battery
cd "$(dirname "$0")"
echo "=== connectors $(date +%T)"; ~/Projects/ThePlace/VAPMIP/.venv/bin/python -u connector_models.py > run_connectors.log 2>&1; echo "done connectors $(date +%T)"
for r in classes_o2 classes_o3; do
  echo "=== $r $(date +%T)"; ~/Projects/ThePlace/VAPMIP/.venv/bin/python -u typical_steps.py --rep=$r > run_$r.log 2>&1; echo "done $r $(date +%T)"
done
