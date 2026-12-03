#!/usr/bin/env python3
"""Genera slot FT8 simulati (12 kHz, 16 bit, 15 s) con SNR noto, per misurare il decoder.

Richiede il pacchetto tornadoft8 (TornadoFT8/core): PYTHONPATH=<TornadoFT8>.
  gen.py OUTDIR            -> crea single_<snr>_<n>.wav e busy_<n>.wav + truth.json
"""
import json
import os
import random
import sys

import numpy as np

from tornadoft8.core import messages, modem
from tornadoft8.core.wav import write_wav

FS = 12000
SIGMA = 1000.0                      # rumore (conteggi), potenza in 2500 Hz = sigma^2 * 2500/6000


def rand_call(rng):
    pre = rng.choice(["I", "K", "W", "DL", "F", "G", "EA", "OH", "SP", "JA", "VK", "PY", "LU", "UA"])
    return pre + str(rng.randint(0, 9)) + "".join(rng.choice("ABCDEFGHIJKLMNOPQRSTUVWXYZ") for _ in range(rng.choice([2, 3])))


def rand_msg(rng):
    a, b = rand_call(rng), rand_call(rng)
    grid = rng.choice("ABCDEFGHIJKLMNOPQR") + rng.choice("ABCDEFGHIJKLMNOPQR") + str(rng.randint(0, 9)) + str(rng.randint(0, 9))
    kind = rng.choice(["cq", "grid", "rpt", "rrpt", "rr73"])
    if kind == "cq":
        return f"CQ {a} {grid}"
    if kind == "grid":
        return f"{a} {b} {grid}"
    rpt = f"{rng.randint(-24, 9):+03d}"
    if kind == "rpt":
        return f"{a} {b} {rpt}"
    if kind == "rrpt":
        return f"{a} {b} R{rpt}"
    return f"{a} {b} RR73"


def make_slot(rng, sigs):
    """sigs = [(msg, f0, dt, snr)] -> int16 slot."""
    x = np.zeros(15 * FS, dtype=np.float64)
    for msg, f0, dt, snr in sigs:
        pay = messages.pack(msg)
        a = np.sqrt(2.0 * 10 ** (snr / 10.0) * SIGMA ** 2 * 2500.0 / 6000.0)
        w = modem.synth(modem.tones_from_payload(pay), f0, 1.0)
        i0 = int(round((0.5 + dt) * FS))
        n = min(len(w), len(x) - i0)
        x[i0:i0 + n] += a * w[:n]
    x += np.random.default_rng(rng.randint(0, 2 ** 31)).normal(0.0, SIGMA, len(x))
    return np.clip(x, -32768, 32767)


def main(out):
    os.makedirs(out, exist_ok=True)
    rng = random.Random(7)
    truth = {}
    for snr in (-12, -15, -17, -19, -21, -23):
        for n in range(30):
            msg = rand_msg(rng)
            f0 = rng.uniform(300, 3500)
            dt = rng.uniform(-0.4, 1.0)
            name = f"single_{abs(snr)}_{n:02d}.wav"
            x = make_slot(rng, [(msg, f0, dt, snr)])
            write_wav(os.path.join(out, name), x / 32768.0, FS)
            truth[name] = [{"msg": msg, "f": round(f0), "dt": round(dt, 2), "snr": snr}]
    for n in range(40):
        sigs = []
        freqs = []
        while len(sigs) < 14:
            f0 = rng.uniform(250, 3600)
            if any(abs(f0 - f) < 70 for f in freqs):
                continue
            freqs.append(f0)
            sigs.append((rand_msg(rng), f0, rng.uniform(-0.3, 0.9), rng.uniform(-23, -3)))
        name = f"busy_{n:02d}.wav"
        write_wav(os.path.join(out, name), make_slot(rng, sigs) / 32768.0, FS)
        truth[name] = [{"msg": m, "f": round(f), "dt": round(d, 2), "snr": round(s)} for m, f, d, s in sigs]
    json.dump(truth, open(os.path.join(out, "truth.json"), "w"), indent=1)
    print(len(truth), "file in", out)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "bench_wav")
