#!/bin/sh
# One-time setup of a fresh Ubuntu 22.04/24.04 server (tested target: Oracle Cloud Always Free, ARM or x86).
# Run as the default user (ubuntu) with sudo rights:
#   curl -fsSL https://raw.githubusercontent.com/MohammedError/EDit/<branch>/deploy/server-setup.sh -o setup.sh
#   sh setup.sh
# Installs Docker, opens ports 80/443 in the OS firewall, enables automatic security updates and adds swap.
# Oracle Cloud ALSO needs ingress rules for TCP 80 and 443 in the VCN security list (web console, see docs).
set -eu

echo "== System updates"
sudo apt-get update -y
sudo DEBIAN_FRONTEND=noninteractive apt-get upgrade -y
sudo DEBIAN_FRONTEND=noninteractive apt-get install -y ca-certificates curl git unattended-upgrades
sudo dpkg-reconfigure -f noninteractive unattended-upgrades

echo "== Docker"
if ! command -v docker >/dev/null 2>&1; then
	curl -fsSL https://get.docker.com | sudo sh
fi
sudo usermod -aG docker "$USER"

echo "== Firewall: allow HTTP/HTTPS"
# Oracle's Ubuntu images ship iptables rules that reject everything except SSH.
if command -v iptables >/dev/null 2>&1; then
	for port in 80 443; do
		sudo iptables -C INPUT -p tcp --dport "$port" -j ACCEPT 2>/dev/null \
			|| sudo iptables -I INPUT 5 -p tcp --dport "$port" -j ACCEPT
	done
	sudo iptables -C INPUT -p udp --dport 443 -j ACCEPT 2>/dev/null \
		|| sudo iptables -I INPUT 5 -p udp --dport 443 -j ACCEPT
	if command -v netfilter-persistent >/dev/null 2>&1; then
		sudo netfilter-persistent save
	fi
fi
if command -v ufw >/dev/null 2>&1 && sudo ufw status | grep -q "Status: active"; then
	sudo ufw allow 80/tcp
	sudo ufw allow 443/tcp
	sudo ufw allow 443/udp
fi

echo "== Swap (2 GB) for small machines"
if ! swapon --show | grep -q /swapfile; then
	sudo fallocate -l 2G /swapfile
	sudo chmod 600 /swapfile
	sudo mkswap /swapfile
	sudo swapon /swapfile
	echo "/swapfile none swap sw 0 0" | sudo tee -a /etc/fstab >/dev/null
fi

echo
echo "Done. Log out and back in (so the docker group applies), then follow docs/deployment.md 'First deployment'."
