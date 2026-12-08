#!/bin/bash
# usage: deploy_private.sh "virtualbox,libvirt,hyperv" [up|destroy]
# Multi-hypervisor: every name in the list gets its own VM with its own state dir.
set -euo pipefail
cd "$(dirname "$0")/.."
ACTION="${2:-up}"
IFS=',' read -ra HVS <<< "$1"
for hv in "${HVS[@]}"; do
  hv="$(echo "$hv" | xargs)"
  echo "=== $ACTION on $hv ==="
  export HYPERVISOR="$hv" VAGRANT_DOTFILE_PATH=".vagrant-$hv" VAGRANT_DEFAULT_PROVIDER="$hv"
  if [ "$ACTION" = "up" ]; then vagrant up --provider="$hv" --provision
  else vagrant destroy -f; fi
done
