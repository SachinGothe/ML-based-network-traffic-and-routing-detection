#!/bin/bash
# Run once inside Ubuntu (WSL):  bash setup.sh
sudo apt update
sudo apt install -y mininet openvswitch-switch iperf3 python3-pip
sudo service openvswitch-switch start
pip3 install -r requirements.txt --break-system-packages
echo "Setup done. Test with: sudo mn --test pingall"
