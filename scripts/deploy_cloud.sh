#!/bin/bash
# usage: deploy_cloud.sh aws|azure|gcp|oracle [apply|destroy]
set -euo pipefail
cd "$(dirname "$0")/../terraform/$1"
terraform init -input=false
terraform "${2:-apply}" -auto-approve -input=false
if [ "${2:-apply}" = "apply" ]; then terraform output; fi
