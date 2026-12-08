FROM jenkins/jenkins:lts-jdk17
USER root
RUN apt-get update && apt-get install -y docker.io python3 python3-yaml jq curl unzip gnupg \
 && curl -fsSL https://apt.releases.hashicorp.com/gpg | gpg --dearmor -o /usr/share/keyrings/hc.gpg \
 && echo "deb [signed-by=/usr/share/keyrings/hc.gpg] https://apt.releases.hashicorp.com bookworm main" > /etc/apt/sources.list.d/hc.list \
 && apt-get update && apt-get install -y terraform \
 && curl -fsSLo /usr/local/bin/kubectl "https://dl.k8s.io/release/$(curl -Ls https://dl.k8s.io/release/stable.txt)/bin/linux/amd64/kubectl" \
 && chmod +x /usr/local/bin/kubectl && rm -rf /var/lib/apt/lists/*
USER jenkins
RUN jenkins-plugin-cli --plugins workflow-aggregator git credentials-binding pipeline-stage-view
