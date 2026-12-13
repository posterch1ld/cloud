#!/bin/bash
# Prints the URL of the first public deployment that currently exists.
cd "$(dirname "$0")/../terraform" || exit 1
for pair in oracle:oracle_url aws:ec2_url azure:azure_url gcp:gcp_url; do
  d="${pair%%:*}"; o="${pair##*:}"
  if [ -f "$d/terraform.tfstate" ] && u=$(cd "$d" && terraform output -raw "$o" 2>/dev/null) && [ -n "$u" ]; then
    echo "$u"; exit 0
  fi
done
exit 1
