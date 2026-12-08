#!/bin/bash
set -e
apt-get update -y
apt-get install -y docker.io
systemctl enable --now docker
docker run -d --restart always --name app -p 8080:8080 -e CLOUD_NAME=${cloud} ${image}
