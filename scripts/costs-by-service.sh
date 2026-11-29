#!/usr/bin/env bash
# Print last month's AWS cost, grouped by service.
set -euo pipefail

START=$(date -d "$(date +%Y-%m-01) -1 month" +%Y-%m-%d)
END=$(date +%Y-%m-01)

echo "AWS cost by service: $START to $END"
aws ce get-cost-and-usage \
  --time-period Start="$START",End="$END" \
  --granularity MONTHLY \
  --metrics UnblendedCost \
  --group-by Type=DIMENSION,Key=SERVICE \
  --query 'ResultsByTime[0].Groups[].[Keys[0],Metrics.UnblendedCost.Amount]' \
  --output text
