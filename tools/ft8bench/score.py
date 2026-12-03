#!/usr/bin/env python3
"""Esegue ft8bench su un set di WAV e confronta con truth.json.
  score.py DIR [--bench PATH] [--args "-c 1 -s 1"]  -> tabella decodifiche corrette/falsi per categoria
"""
import argparse
import collections
import json
import os
import re
import subprocess

LINE = re.compile(r"^\d{6}\s+(-?\d+)\s+(-?\d+\.\d)\s+(\d+)\s+~\s+(.*)$")


def norm(s):
    return " ".join(s.upper().replace("<", "").replace(">", "").split())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("dir")
    ap.add_argument("--bench", default="/tmp/jb3/ft8bench")
    ap.add_argument("--args", default="-c 1 -s 1")
    a = ap.parse_args()
    truth = json.load(open(os.path.join(a.dir, "truth.json")))
    files = sorted(truth)
    dec = collections.defaultdict(list)
    cur = None
    cmd = [a.bench] + a.args.split() + [os.path.join(a.dir, f) for f in files]
    out = subprocess.run(cmd, capture_output=True, text=True, cwd="/tmp").stdout
    for ln in out.splitlines():
        if ln.startswith("#FILE"):
            cur = os.path.basename(ln.split(None, 1)[1].strip())
            continue
        m = LINE.match(ln)
        if m and cur:
            msg = m.group(4).rstrip()
            msg = re.sub(r"\s+\S$", "", msg) if re.search(r"\s[a-z?]$", msg) else msg
            dec[cur].append((int(m.group(3)), norm(msg)))
    cat = collections.defaultdict(lambda: [0, 0, 0])      # tot, ok, falsi
    for f in files:
        key = f.split("_")[0] + (("_-" + f.split("_")[1]) if f.startswith("single") else "")
        tm = {norm(t["msg"]) for t in truth[f]}
        got = {m for _, m in dec.get(f, [])}
        cat[key][0] += len(tm)
        cat[key][1] += len(tm & got)
        cat[key][2] += len(got - tm)
    print("opzioni:", a.args)
    for k in sorted(cat):
        t, ok, fa = cat[k]
        print(f"{k:12s} decodificati {ok:4d}/{t:<4d} ({100*ok/t:5.1f}%)  falsi {fa}")
    tot = sum(v[1] for v in cat.values())
    fal = sum(v[2] for v in cat.values())
    print(f"TOTALE ok={tot} falsi={fal}")


if __name__ == "__main__":
    main()
