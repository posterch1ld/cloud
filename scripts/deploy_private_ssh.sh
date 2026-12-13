#!/bin/bash
# usage: deploy_private_ssh.sh HYPERVISOR IMAGE PUBLIC_URL [deploy|remove]
# Needs env SSH_KEY_FILE (path to the SSH private key Jenkins uses).
set -euo pipefail
HV="$1"; IMAGE="$2"; PUBLIC_URL="${3:-}"; ACTION="${4:-deploy}"
cd "$(dirname "$0")/.."

read -r HOST PORT USER < <(python3 - "$HV" <<'PY'
import sys, yaml
t = yaml.safe_load(open("config/private-targets.yaml"))["targets"][sys.argv[1]]
print(t["host"], t.get("port", 22), t.get("user", "ubuntu"))
PY
)

echo "=== $ACTION on $HV ($USER@$HOST:$PORT) ==="
SSH=(ssh -i "$SSH_KEY_FILE" -p "$PORT" -o StrictHostKeyChecking=accept-new -o UserKnownHostsFile=/tmp/known_hosts_jenkins -o ConnectTimeout=15 -o BatchMode=yes "$USER@$HOST")

if ! "${SSH[@]}" true; then
  echo "ERROR: Jenkins cannot reach $USER@$HOST:$PORT over SSH."
  echo "Check: VM is running, SSH server installed, port-forward/IP in config/private-targets.yaml, public key in ~/.ssh/authorized_keys."
  exit 1
fi

if [ "$ACTION" = "remove" ]; then
  "${SSH[@]}" 'sudo docker rm -f app || true'
  echo "Removed app from $HV"
  exit 0
fi

# Private servers may only allow private source addresses (this also validates the file)
UFW_RULES="$(python3 scripts/firewall_to_ufw.py config/firewall-private.yaml --private-only)"

"${SSH[@]}" 'sudo bash -s' <<REMOTE
set -e
if ! command -v docker >/dev/null 2>&1; then apt-get update -y && apt-get install -y docker.io && systemctl enable --now docker; fi
if ! command -v ufw >/dev/null 2>&1; then apt-get install -y ufw; fi
docker pull "$IMAGE"
docker rm -f app 2>/dev/null || true
# host networking so the ufw firewall really filters the app port
docker run -d --restart always --name app --network host \
  -e ROLE=private -e CLOUD_NAME=private-$HV -e PUBLIC_URL="$PUBLIC_URL" "$IMAGE"
ufw --force reset
ufw default deny incoming
ufw default allow outgoing
$UFW_RULES
ufw --force enable
ufw status verbose
REMOTE
echo "=== $HV done ==="
