#!/bin/bash
set -euo pipefail
cd /root/rke2-lab
image=noble-server-cloudimg-amd64.img
printf "%s  %s\n" 04e8f2461a16a44e78a370284471f29616cdd9baf1893df25807b71f985b6c94 "$image" | sha256sum --check
test -c /dev/kvm
awk '
    /^[^[:space:]]/ { store = ($1 == "lvmthin:" && $2 == "local-lvm") }
    store && $1 == "vgname" && $2 == "pve" { vg=1 }
    store && $1 == "thinpool" && $2 == "data" { pool=1 }
    END {exit !(vg && pool)}
' /etc/pve/storage.cfg
pv=$(pvs --noheadings -o pv_name,vg_name | awk '$2=="pve" {print $1}')
[[ -b "$pv" ]]
disk=$(lsblk -ndo PKNAME "$pv")
udevadm info --query=property --name="/dev/$disk" |
    grep -Fx 'ID_SERIAL=36a4badb02ea338002a64e4f911e7223a'
case ${1:-} in
    server) ids=(201) ;;
    worker-1) ids=(202) ;;
    worker-2) ids=(203) ;;
    workers) ids=(202 203) ;;
    *) echo "Usage: $0 {server|worker-1|worker-2|workers}" >&2; exit 2 ;;
esac
for id in "${ids[@]}"; do
    if [[ -e /etc/pve/qemu-server/$id.conf || -e /etc/pve/lxc/$id.conf ]]; then
        echo "VMID $id is already assigned; review existing guests before retrying." >&2
        exit 1
    fi
done

create_guest() {
    local id=$1 name=$2 memory=$3 node=$4 cpus=$5 mac=$6 disk
    qm create "$id" --name "$name" --ostype l26 --cpu host --sockets 1 --cores 4 \
        --memory "$memory" --balloon 0 --numa 1 --affinity "$cpus" \
        --numa0 "cpus=0-3,hostnodes=$node,memory=$memory,policy=bind" \
        --scsihw virtio-scsi-pci --net0 "virtio=$mac,bridge=vmbr0" \
        --serial0 socket --ciuser ubuntu --sshkeys operator.pub --ipconfig0 ip=dhcp
    qm importdisk "$id" "$image" local-lvm
    disk=$(qm config "$id" | awk '$1=="unused0:" {print $2}')
    [[ "$disk" == local-lvm:vm-"$id"-disk-* ]]
    qm set "$id" --scsi0 "$disk,discard=on" --ide2 local-lvm:cloudinit --boot order=scsi0
    qm resize "$id" scsi0 64G
    qm set "$id" --onboot 1 --startup "order=$((id-200))"
    qm start "$id"
}

for id in "${ids[@]}"; do
    case "$id" in
        201) create_guest 201 rke2-server 16384 0 0,2,4,6 02:54:10:00:02:01 ;;
        202) create_guest 202 rke2-worker-1 12288 1 1,13,3,15 02:54:10:00:02:02 ;;
        203) create_guest 203 rke2-worker-2 12288 1 5,17,7,19 02:54:10:00:02:03 ;;
    esac
done
