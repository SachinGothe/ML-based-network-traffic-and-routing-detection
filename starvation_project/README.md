# ML-Based Detection and Prevention of Traffic Starvation in Multi-Flow Networks

Course: Computer Networks (ACSC501). Tools: Mininet, iperf3, Python, scikit-learn.

## 0. Open in VS Code (Windows + WSL)
1. Install VS Code on Windows and its **WSL** extension (by Microsoft).
2. In the Ubuntu terminal: `cd ~/project && code .`
3. Open the terminal inside VS Code (Ctrl+`) - it is already the Ubuntu shell.

## 1. Install requirements (once)
    bash setup.sh
(installs mininet, openvswitch, iperf3 with apt, and the Python libs in requirements.txt)

## 2. Run in this order
| Step | Command | Output |
|------|---------|--------|
| Test topology | `sudo python3 topo.py` | pingAll 0% dropped |
| Collect data (15-20 min) | `sudo python3 collect.py` | dataset.csv |
| Train model | `python3 train.py` | starvation_model.pkl, confusion_matrix.png |
| Baseline (no ML) | `sudo PYTHONPATH=$(python3 -m site --user-site) python3 prevent.py off` | results_off.csv |
| With ML + tc | `sudo PYTHONPATH=$(python3 -m site --user-site) python3 prevent.py on` | results_on.csv |
| Graphs | `python3 plot_results.py` | fairness_comparison.png, throughput_comparison.png |

`sudo mn -c` cleans up if a run crashes. The `sch_htb` warnings are harmless.
The PYTHONPATH part lets `sudo` find the libraries installed with pip.
