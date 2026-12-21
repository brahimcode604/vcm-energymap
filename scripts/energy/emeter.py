import os, time, glob, subprocess, psutil
RAPL = "/sys/class/powercap/intel-rapl:0"
DOM = {"pkg": RAPL, "core": RAPL + ":0", "uncore": RAPL + ":1"}
ABORT = 95
def _max(p):
    try: return int(open(p + "/max_energy_range_uj").read())
    except Exception: return 2**32
MAXD = {k: _max(p) for k, p in DOM.items()}
def _rd(k):
    try: return int(open(DOM[k] + "/energy_uj").read())
    except Exception: return None
def temp():
    m = 0
    zs = glob.glob("/sys/class/thermal/thermal_zone*")
    pk = [z for z in zs if open(z + "/type").read().strip() == "x86_pkg_temp"]
    for z in (pk or zs):
        try: m = max(m, int(open(z + "/temp").read()) / 1000)
        except Exception: pass
    return m
def freq():
    f = []
    for p in glob.glob("/sys/devices/system/cpu/cpu[0-9]*/cpufreq/scaling_cur_freq"):
        try: f.append(int(open(p).read()) / 1e6)
        except Exception: pass
    return sum(f) / len(f) if f else 0.0
def _loop(stop, rows, dt=1.0):
    prev = {k: _rd(k) for k in DOM}; tp = time.time(); psutil.cpu_percent(None)
    while not stop():
        time.sleep(dt)
        now = time.time(); cur = {k: _rd(k) for k in DOM}
        r = {"t0": tp, "t1": now}
        for k in DOM:
            ok = cur[k] is not None and prev[k] is not None
            r[k + "_J"] = ((cur[k] - prev[k]) % MAXD[k]) / 1e6 if ok else float("nan")
        r.update(temp=temp(), ghz=freq(), cpu_pct=psutil.cpu_percent(None))
        rows.append(r); prev = cur; tp = now
def idle(secs=30):
    rows = []; end = time.time() + secs
    _loop(lambda: time.time() >= end, rows)
    return sum(r["pkg_J"] for r in rows) / (rows[-1]["t1"] - rows[0]["t0"])
def cooldown(target=55, maxwait=1200):
    t = time.time()
    while temp() > target and time.time() - t < maxwait: time.sleep(10)
    return temp()
def measure(cmd, logfile, env=None):
    rows = []; f = open(logfile, "w"); t0 = time.time()
    p = subprocess.Popen(cmd, stdout=f, stderr=subprocess.STDOUT, env=env)
    hot = [0]
    def stop():
        tt = temp()
        hot[0] = hot[0] + 1 if tt > ABORT else 0
        if hot[0] >= 3:
            print(f"[emeter] KILL: temp={tt} apres {time.time()-t0:.0f}s", flush=True); p.kill()
        return p.poll() is not None
    _loop(stop, rows); t1 = time.time(); f.close()
    return rows, t0, t1, p.returncode
def integrate(rows, a, b, key="pkg_J"):
    s = 0.0
    for r in rows:
        ov = min(b, r["t1"]) - max(a, r["t0"])
        if ov > 0: s += r[key] * ov / (r["t1"] - r["t0"])
    return s
