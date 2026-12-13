#!/bin/bash
# usage: deploy_cloud.sh aws|azure|gcp|oracle [apply|destroy]
# apply keeps retrying (cloud free tiers often say "Out of host capacity").
set -uo pipefail
cd "$(dirname "$0")/../terraform/$1"
ACTION="${2:-apply}"
terraform init -input=false || exit 1

if [ "$ACTION" = "destroy" ]; then
  terraform destroy -auto-approve -input=false
  exit $?
fi

for i in $(seq 1 30); do
  if terraform apply -auto-approve -input=false; then
    terraform output
    exit 0
  fi
  echo "Attempt $i failed (often 'Out of host capacity'). Retrying in 120 seconds..."
  sleep 120
done
echo "Gave up after 30 attempts."
exit 1
