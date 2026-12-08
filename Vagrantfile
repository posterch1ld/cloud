# One VM definition, any hypervisor:  HYPERVISOR=virtualbox|libvirt|hyperv|vmware_desktop|parallels vagrant up
require 'yaml'
rules = YAML.load_file(File.join(__dir__, 'config/firewall.yaml'))['rules']
ufw = rules.flat_map do |r|
  (r['sources'] || ['any']).map do |s|
    src = (s == '0.0.0.0/0') ? 'any' : s
    "ufw allow from #{src} to any port #{r['port']} proto #{r['protocol'] || 'tcp'}"
  end
end.join("\n")
hv    = ENV.fetch('HYPERVISOR', 'virtualbox')
image = ENV.fetch('APP_IMAGE', 'hybrid-app:latest')

Vagrant.configure("2") do |c|
  c.vm.box      = "generic/ubuntu2204"      # box exists for all hypervisors above
  c.vm.hostname = "hybrid-#{hv}"
  c.vm.network "private_network", type: "dhcp" unless hv == 'hyperv'
  c.vm.synced_folder ".", "/vagrant", disabled: true

  c.vm.provider("virtualbox")      { |p| p.memory = 1024; p.cpus = 1 }
  c.vm.provider("libvirt")         { |p| p.memory = 1024; p.cpus = 1 }
  c.vm.provider("vmware_desktop")  { |p| p.vmx["memsize"] = "1024" }
  c.vm.provider("hyperv")          { |p| p.memory = 1024; p.cpus = 1 }

  c.vm.provision "shell", inline: <<~SH
    set -e
    apt-get update -y && apt-get install -y docker.io ufw
    systemctl enable --now docker
    docker rm -f app 2>/dev/null || true
    docker run -d --restart always --name app -p 8080:8080 -e CLOUD_NAME=private-#{hv} #{image}
    ufw --force reset
    ufw default deny incoming
    ufw default allow outgoing
    #{ufw}
    ufw --force enable
  SH
end
