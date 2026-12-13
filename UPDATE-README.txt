HYBRID UPDATE - what is in this zip
  app/app.py                    public + private roles (private -> public heartbeat; public -> private blocked)
  Jenkinsfile.public            pipeline 1: public clouds only
  Jenkinsfile.private           pipeline 2: private VMs only (pick hypervisors, deploys over SSH)
  Jenkinsfile.hybrid            pipeline 3: both (public first, then private)
  config/firewall-private.yaml  private firewall (private address ranges only; public addresses are rejected)
  config/private-targets.yaml   where Jenkins finds each hypervisor's VM
  scripts/deploy_private_ssh.sh, firewall_to_ufw.py, public_url.sh, deploy_cloud.sh (auto-retry)
  .gitattributes                keeps Linux line endings
Copy these into your hybrid-cloud folder (keep the folder structure), then git add / commit / push.
config/firewall.yaml stays as the PUBLIC firewall.
You can delete the old file named Jenkinsfile once the three new jobs exist.
