#!/usr/bin/env python3
"""Mesure l'écart voix / musique et le niveau des bruitages d'un mix, sans l'écouter.

Rend séparément le bus voix et le bus musique (après ducking) d'une conduite, puis
compare leurs niveaux par fenêtres de 100 ms. Le kit vise 18 à 22 dB d'écart médian ;
sous 15 dB sur une phrase, la musique risque de gêner la compréhension.

Usage : python3 mesure_ecarts.py mix_v4     (nom du module de mix, sans .py)
"""
import importlib
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np

import mix_v2 as v2
from mix import clip_chain

mod = importlib.import_module(sys.argv[1] if len(sys.argv) > 1 else "mix_v4")
clips, total, dips, swells = mod.build_timeline()
inputs, chains = [], []
for i, c in enumerate(clips):
    if c.loop_len:
        inputs += ["-stream_loop", "-1"]
    inputs += ["-i", str(c.path)]
    chains.append(clip_chain(i, c))


def bus(name):
    ids = [f"[c{i}]" for i, c in enumerate(clips) if c.bus == name]
    if len(ids) == 1:
        return f"{ids[0]}anull[{name}]"
    return "".join(ids) + f"amix=inputs={len(ids)}:normalize=0:dropout_transition=0[{name}]"


graph = chains + [
    bus("vox"), bus("sfx"), bus("amb"), bus("mus"), "[vox]asplit=2[vox1][voxsc]", "[amb]anullsink",
    f"[mus]volume='{v2.music_env(dips, swells)}':eval=frame[musd]",
    f"[musd][voxsc]{getattr(mod, 'DUCK', v2.DUCK)}[md]",
    f"[vox1]apad,atrim=0:{total:.3f}[vo]", f"[md]apad,atrim=0:{total:.3f}[mo]",
    f"[sfx]apad,atrim=0:{total:.3f}[so]",
]
tmp = Path(tempfile.mkdtemp())
outs = []
for label in ("vo", "mo", "so"):
    outs += ["-map", f"[{label}]", "-ac", "1", "-ar", "16000", "-f", "f32le", str(tmp / f"{label}.raw")]
subprocess.run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", ";".join(graph), *outs],
               check=True)
vo, mo, so = (np.fromfile(tmp / f"{n}.raw", dtype=np.float32) for n in ("vo", "mo", "so"))
w = 1600  # 100 ms à 16 kHz
n = min(len(vo), len(mo), len(so)) // w * w


def db(x):
    return 20 * np.log10(np.sqrt(np.mean(x[:n].reshape(-1, w) ** 2, axis=1)) + 1e-9)


V, M, S = db(vo), db(mo), db(so)
talk = V > -35
print(f"Voix : {np.median(V[talk]):.1f} dB | musique sous la voix : {np.median(M[talk]):.1f} dB | "
      f"musique dans les pauses : {np.median(M[~talk]):.1f} dB | écart médian : "
      f"{np.median(V[talk] - M[talk]):.1f} dB")
for c in clips:
    a, b = int(c.at * 10), int(c.end * 10)
    t = talk[a:b]
    if c.bus == "vox" and t.any():
        print(f"  {c.name[:34]:34s} écart voix/musique {np.median(V[a:b][t] - M[a:b][t]):5.1f} dB")
    elif c.bus == "sfx":
        under = f" | sous la voix : {np.median(V[a:b][t] - S[a:b][t]):.1f} dB plus bas" if t.any() else ""
        print(f"  {c.name[:34]:34s} crête {S[a:b].max():6.1f} dB{under}")
