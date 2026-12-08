# Hybrid Cloud Starter (Jenkins + Terraform + Docker + Kubernetes)

## What you get
- **Jenkinsfile**: pipeline with a "Build with Parameters" form. Choose `public`, `private` or `hybrid`.
- **Public**: AWS (EC2 + Lambda), Azure VM, GCP VM, Oracle VM via Terraform (`terraform/*`).
- **Private**: on-prem VMs on VirtualBox, KVM/libvirt, Hyper-V, VMware, Parallels via Vagrant. List several (`virtualbox,libvirt`) for multi-hypervisor.
- **One editable firewall**: `config/firewall.yaml`, applied to every cloud's firewall and to `ufw` inside private VMs. Default is deny.
- **Docker** image of the sample app, **Kubernetes** manifests (`k8s/`) as an optional target.
- No GitHub Actions, Vercel or Firebase.

## Step 1: Host Jenkins (this is the "hosting")
Run on any Linux machine or a small EC2/VM you own:
    cd jenkins && docker compose up -d --build
Open http://SERVER_IP:8081, finish setup, then create a *Pipeline from SCM* job pointing at your Git repo (GitLab, Gitea, Bitbucket, or any Git URL).
For private mode, run a Jenkins agent labelled `onprem` on the machine that has your hypervisors and Vagrant installed.

## Step 2: Add Jenkins credentials (IDs used by the Jenkinsfile)
registry-creds, aws-creds, azure-sp-json, gcp-sa-key, gcp-project, oci-config, oci-compartment, ssh-public-key, kubeconfig.
Only add those for the targets you use.

## Step 3: Run
Build with Parameters -> pick mode, clouds, hypervisors -> Build. Outputs (URLs) appear in the console log.

## Editing the firewall
- Edit `config/firewall.yaml` and re-run, or
- `python3 scripts/firewall.py add https 443 --source 10.0.0.0/8`, `remove`, `list`, or
- Paste full YAML into the `FIREWALL_YAML` job parameter.

## Notes
- Terraform state is local to the Jenkins workspace. For real use add an S3/GCS/Azure backend.
- Tighten SSH (22) to your own IP before going live.
- Tear down with the `DESTROY` parameter.
