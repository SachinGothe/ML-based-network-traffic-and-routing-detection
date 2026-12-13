# Step 6: live detection + prevention.
#   sudo PYTHONPATH=$(python3 -m site --user-site) python3 prevent.py off   (no ML, baseline)
#   sudo PYTHONPATH=$(python3 -m site --user-site) python3 prevent.py on    (ML + tc limit)
import sys, re, time, csv, os
from mininet.net import Mininet
from mininet.link import TCLink
from mininet.node import OVSBridge
from mininet.log import setLogLevel

mode = sys.argv[1] if len(sys.argv) > 1 else 'off'
assert mode in ('on', 'off'), "usage: prevent.py on|off"
setLogLevel('warning')
T = 30                      # test length in seconds
UDP_RATE = '20M'            # aggressive flow
LIMIT = '3mbit'             # tc rate applied to the aggressive flow (fair share = 3.3 Mbps)
ports = {'h1': 5201, 'h2': 5202, 'h3': 5203}
features = ['is_udp', 'mbps', 'prev_mbps', 'total_mbps', 'jain']

if mode == 'on':
    import joblib, pandas as pd
    model = joblib.load('starvation_model.pkl')

def jain(x):
    s = sum(x)
    return s * s / (len(x) * sum(v * v for v in x)) if s > 0 else 0

def latest_rate(path):
    """Newest 1-second interval (Mbps) from an iperf3 server text log."""
    try:
        txt = open(path).read()
    except Exception:
        return 0.0
    best_end, best_val = -1, 0.0
    for m in re.finditer(r'(\d+\.\d+)-(\d+\.\d+)\s+sec.*?([\d.]+)\s+([KMG])bits/sec', txt):
        a, b = float(m.group(1)), float(m.group(2))
        if abs((b - a) - 1.0) < 0.2 and b > best_end:
            v = float(m.group(3)); u = m.group(4)
            v = v / 1000 if u == 'K' else v * 1000 if u == 'G' else v
            best_end, best_val = b, v
    return best_val

net = Mininet(link=TCLink, switch=OVSBridge, controller=None)
h = {k: net.addHost(k) for k in ('h1', 'h2', 'h3', 'h4')}
s1 = net.addSwitch('s1'); s2 = net.addSwitch('s2')
for k in ('h1', 'h2', 'h3'):
    net.addLink(h[k], s1, bw=100)
net.addLink(s1, s2, bw=10, delay='5ms')
net.addLink(s2, h['h4'], bw=100)
net.start()

rows = []
try:
    for p in ports.values():
        f = '/tmp/live%d.txt' % p
        if os.path.exists(f): os.remove(f)
        h['h4'].popen(['iperf3', '-s', '-p', str(p), '-i', '1', '--forceflush', '--logfile', f])
    time.sleep(2)
    ip = h['h4'].IP()
    h['h1'].popen(['iperf3', '-c', ip, '-p', '5201', '-u', '-b', UDP_RATE, '-t', str(T)])
    h['h2'].popen(['iperf3', '-c', ip, '-p', '5202', '-t', str(T)])
    h['h3'].popen(['iperf3', '-c', ip, '-p', '5203', '-t', str(T)])

    prev = [0.0, 0.0, 0.0]
    active = False
    for t in range(1, T + 1):
        time.sleep(1)
        cur = [latest_rate('/tmp/live%d.txt' % ports[k]) for k in ('h1', 'h2', 'h3')]
        total, jn = sum(cur), jain(cur)
        flag = 0
        if mode == 'on' and not active and t >= 2:
            X = pd.DataFrame([[1 if i == 0 else 0, cur[i], prev[i], total, jn]
                              for i in range(3)], columns=features)
            if model.predict(X).sum() > 0:
                # starvation predicted -> limit the aggressive UDP flow
                h['h1'].cmd('tc qdisc replace dev h1-eth0 root tbf rate %s burst 32kbit latency 50ms' % LIMIT)
                active = True
                flag = 1
                print('t=%d: starvation predicted -> limiting h1 to %s' % (t, LIMIT))
        rows.append([t] + [round(v, 2) for v in cur] + [round(jn, 3), int(active)])
        print(t, [round(v, 2) for v in cur], 'Jain =', round(jn, 3), '| limit active:', active)
        prev = cur
finally:
    net.stop()
    os.system('pkill iperf3 > /dev/null 2>&1')

with open('results_%s.csv' % mode, 'w', newline='') as f:
    w = csv.writer(f)
    w.writerow(['sec', 'h1_mbps', 'h2_mbps', 'h3_mbps', 'jain', 'limit_active'])
    w.writerows(rows)

tail = rows[-15:]
print('\nMode:', mode)
print('Avg Jain (last 15 s):', round(sum(r[4] for r in tail) / len(tail), 3))
print('Avg TCP throughput h2/h3 (last 15 s): %.2f / %.2f Mbps' % (
    sum(r[2] for r in tail) / len(tail), sum(r[3] for r in tail) / len(tail)))
print('Saved results_%s.csv' % mode)
