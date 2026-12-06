"""Battery life of an IoT node: LDO vs buck.

Mode 1 (default): uses the same behavioral models as the LTspice schematic.
Mode 2: python analyze.py iot_node.log  -> reads .meas results from the LTspice log.
"""
import re, sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

CAP_MAH, USABLE = 1000, 0.8
T_MEAS, T_TX = 0.05, 0.2
VOUT, ETA = 3.3, 0.9
I_SLEEP, I_MEAS, I_TX = 5e-6, 3e-3, 25e-3
IQ = {"LDO": 3e-6, "Buck": 2.5e-6}

def model_currents(vbat):
    loads = dict(sleep=I_SLEEP, meas=I_MEAS, tx=I_TX)
    ldo = {k: v + IQ["LDO"] for k, v in loads.items()}
    buck = {k: VOUT * v / (ETA * vbat) + IQ["Buck"] for k, v in loads.items()}
    return {"LDO": ldo, "Buck": buck}

def parse_log(path):
    text = open(path, errors="ignore").read()
    out = {"LDO": {}, "Buck": {}}
    for name, key in [("ibat_sleep", "sleep"), ("ibat_meas", "meas"), ("ibat_tx", "tx")]:
        m = re.search(r"Measurement:\s*%s\s*\n(.*?)(?:\n\s*\n|\Z)" % name, text, re.I | re.S)
        rows = [r.split() for r in m.group(1).splitlines()[1:] if r.strip()]
        out["LDO"][key] = float(rows[0][1])
        out["Buck"][key] = float(rows[1][1])
    return out

def life_days(i, interval):
    t_sleep = interval - T_MEAS - T_TX
    i_avg = (i["sleep"] * t_sleep + i["meas"] * T_MEAS + i["tx"] * T_TX) / interval
    return CAP_MAH * USABLE / (i_avg * 1e3) / 24

def run(scenarios, tag):
    intervals = np.logspace(0.5, 4, 200)
    fig, ax = plt.subplots(figsize=(7, 4.5))
    for label, cur in scenarios.items():
        ax.semilogx(intervals, [life_days(cur, t) for t in intervals], label=label)
        print(f"{tag} {label}: {life_days(cur, 600):.0f} days at 10 min interval")
    ax.set_xlabel("Wake-up interval (s)")
    ax.set_ylabel("Battery life (days)")
    ax.grid(True, which="both", alpha=0.3)
    ax.legend()
    fig.tight_layout()
    fig.savefig(f"battery_life_{tag}.png", dpi=200)

if __name__ == "__main__":
    if len(sys.argv) > 1:
        run(parse_log(sys.argv[1]), "ltspice")
    else:
        for vbat in (3.7, 6.0):
            cur = model_currents(vbat)
            run({f"{k} ({vbat} V in)": v for k, v in cur.items()}, f"{vbat:g}V")