# Step 7: before/after graphs (run after both prevent.py off and on):  python3 plot_results.py
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

off = pd.read_csv('results_off.csv')
on = pd.read_csv('results_on.csv')

plt.figure(figsize=(7, 4))
plt.plot(off['sec'], off['jain'], label='Without ML', marker='o')
plt.plot(on['sec'], on['jain'], label='With ML + tc', marker='o')
plt.axhline(1.0, color='gray', ls='--', lw=0.8)
plt.xlabel('Time (s)'); plt.ylabel("Jain's fairness index"); plt.ylim(0, 1.05)
plt.title('Fairness before vs after'); plt.legend(); plt.tight_layout()
plt.savefig('fairness_comparison.png', dpi=150)

fig, ax = plt.subplots(1, 2, figsize=(11, 4), sharey=True)
for a, df, title in ((ax[0], off, 'Without ML'), (ax[1], on, 'With ML + tc')):
    for c, lbl in (('h1_mbps', 'h1 (UDP)'), ('h2_mbps', 'h2 (TCP)'), ('h3_mbps', 'h3 (TCP)')):
        a.plot(df['sec'], df[c], label=lbl)
    a.set_title(title); a.set_xlabel('Time (s)'); a.legend()
ax[0].set_ylabel('Throughput (Mbps)')
plt.tight_layout(); plt.savefig('throughput_comparison.png', dpi=150)
print('Saved fairness_comparison.png and throughput_comparison.png')
