# Step 4: collect labeled data  ->  dataset.csv   (run: sudo python3 collect.py)
import json, time, csv, os, subprocess, traceback
from mininet.net import Mininet
from mininet.link import TCLink
from mininet.node import OVSBridge
from mininet.log import setLogLevel

setLogLevel('warning')
T = 15
REPS = 4
UDP_RATES = [0, 2, 4, 6, 8, 10, 15, 20, 30]   # 0 = all three flows are TCP (fair case)
FAIR = 10 / 3.0
THRESH = 0.5 * FAIR                            # starved if below 50% of fair share
ports = {'h1': 5201, 'h2': 5202, 'h3': 5203}

def jain(x):
    s = sum(x)
    return s * s / (len(x) * sum(v * v for v in x)) if s > 0 else 0

def run_once(rate):
    net = Mininet(link=TCLink, switch=OVSBridge, controller=None)
    h = {k: net.addHost(k) for k in ('h1', 'h2', 'h3', 'h4')}
    s1 = net.addSwitch('s1'); s2 = net.addSwitch('s2')
    for k in ('h1', 'h2', 'h3'):
        net.addLink(h[k], s1, bw=100)
    net.addLink(s1, s2, bw=10, delay='5ms')
    net.addLink(s2, h['h4'], bw=100)
    net.start()
    try:
        for p in ports.values():
            f = '/tmp/s%d.json' % p
            if os.path.exists(f): os.remove(f)
            h['h4'].popen(['iperf3', '-s', '-p', str(p), '-1', '-J', '--logfile', f])
        time.sleep(2)
        ip = h['h4'].IP()
        for k in ('h1', 'h2', 'h3'):
            cmd = ['iperf3', '-c', ip, '-p', str(ports[k]), '-t', str(T)]
            if k == 'h1' and rate > 0:
                cmd += ['-u', '-b', '%dM' % rate]
            h[k].popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        time.sleep(T + 6)
        rates = {}
        for k, p in ports.items():
            with open('/tmp/s%d.json' % p) as f:
                d = json.load(f)
            rates[k] = [i['sum']['bits_per_second'] / 1e6 for i in d['intervals']][:T]
    finally:
        net.stop()
        os.system('pkill iperf3 > /dev/null 2>&1')
    return rates

rows = []
run_id = 0
for rate in UDP_RATES:
    for rep in range(REPS):
        run_id += 1
        try:
            r = run_once(rate)
        except Exception as e:
            print('run', run_id, 'udp_rate', rate, 'FAILED:', repr(e))
            traceback.print_exc()
            os.system('mn -c > /dev/null 2>&1')
            continue
        n = min(len(v) for v in r.values())
        for i in range(n - 1):   # features at second i, label = starved at second i+1
            cur = [r[k][i] for k in ('h1', 'h2', 'h3')]
            total = sum(cur); jn = jain(cur)
            for idx, k in enumerate(('h1', 'h2', 'h3')):
                prev = r[k][i - 1] if i > 0 else 0.0
                nxt = r[k][i + 1]
                rows.append([run_id, i + 1, k, int(k == 'h1' and rate > 0), rate,
                             round(cur[idx], 3), round(prev, 3), round(total, 3),
                             round(jn, 3), int(nxt < THRESH)])
        print('done run', run_id, 'udp_rate =', rate, 'rows so far:', len(rows))

with open('dataset.csv', 'w', newline='') as f:
    w = csv.writer(f)
    w.writerow(['run', 'sec', 'flow', 'is_udp', 'udp_rate', 'mbps', 'prev_mbps',
                'total_mbps', 'jain', 'starved_next'])
    w.writerows(rows)
print('saved dataset.csv with', len(rows), 'rows')
