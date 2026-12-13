# Step 2: test topology (3 senders -> s1 -> 10 Mbps bottleneck -> s2 -> h4)
from mininet.net import Mininet
from mininet.link import TCLink
from mininet.cli import CLI
from mininet.node import OVSBridge
from mininet.log import setLogLevel

setLogLevel('info')
net = Mininet(link=TCLink, switch=OVSBridge, controller=None)
h1 = net.addHost('h1')  # aggressive UDP sender
h2 = net.addHost('h2')  # TCP sender
h3 = net.addHost('h3')  # TCP sender
h4 = net.addHost('h4')  # receiver
s1 = net.addSwitch('s1')
s2 = net.addSwitch('s2')
for h in (h1, h2, h3):
    net.addLink(h, s1, bw=100)
net.addLink(s1, s2, bw=10, delay='5ms')  # bottleneck link
net.addLink(s2, h4, bw=100)
net.start()
net.pingAll()
CLI(net)
net.stop()
