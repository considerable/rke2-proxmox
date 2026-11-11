#!/bin/sh
set -u
systemctl stop t410-wifi-routing.timer t410-wifi-dhcp.service t410-wifi-station.service 2>/dev/null || true
systemctl disable t410-wifi-routing.timer t410-wifi-dhcp.service t410-wifi-station.service 2>/dev/null || true
ip link set eno1 up
ip route del default dev wlx9cefd5f8f4e7 metric 50 2>/dev/null || true
ip route del 192.168.12.1/32 dev wlx9cefd5f8f4e7 2>/dev/null || true
ip rule del priority 10410 2>/dev/null || true
ip rule del priority 10411 2>/dev/null || true
ip route flush table 410 2>/dev/null || true
ip route flush table 411 2>/dev/null || true
ip addr flush dev wlx9cefd5f8f4e7 scope global 2>/dev/null || true
rm -f /run/t410-wifi/lease.json /run/t410-wifi/health.json /run/t410-wifi/mode.json /run/t410-wifi/force-wifi.json
rm -f /etc/udev/rules.d/80-t410-wifi.rules
udevadm control --reload-rules
ip route replace default via 192.168.12.1 dev vmbr0 metric 100
for address in 192.168.12.221 192.168.12.222 192.168.12.223; do
  iptables -t nat -D POSTROUTING -s "$address/32" -o wlx9cefd5f8f4e7 -j MASQUERADE 2>/dev/null || true
  iptables -D FORWARD -i vmbr0 -o wlx9cefd5f8f4e7 -s "$address/32" -j ACCEPT 2>/dev/null || true
  iptables -D FORWARD -i wlx9cefd5f8f4e7 -o vmbr0 -d "$address/32" -m conntrack --ctstate ESTABLISHED,RELATED -j ACCEPT 2>/dev/null || true
done
rm -f /etc/sysctl.d/90-t410-wifi-routing.conf
sysctl -w net.ipv4.ip_forward=0 net.ipv4.conf.all.rp_filter=2 net.ipv4.conf.default.rp_filter=0 net.ipv4.conf.all.arp_ignore=0 net.ipv4.conf.all.arp_announce=0 net.ipv4.conf.all.send_redirects=1 net.ipv4.conf.default.send_redirects=1 net.ipv4.conf.vmbr0.send_redirects=1
