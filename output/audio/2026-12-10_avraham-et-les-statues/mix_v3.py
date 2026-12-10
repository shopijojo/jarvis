#!/usr/bin/env python3
"""Mixage v3 du conte « Avraham et les statues » : la narration de Jordan.

La narration vient d'un seul fichier généré par Jordan sur ElevenLabs (voix Nimrod,
Eleven v4, stabilité 0,5, similarité 0,75) : stems_v3/narration_jordan_nimrod_v4.mp3.
Elle garde un seul gain sur toute sa durée. Les répliques de Terah et d'Avraham,
les bruitages et la musique sont ceux de la v2 (mêmes réglages de mix).

Le fichier ne contient pas de minutage mot par mot : il est découpé dans ses
silences. Découpage déduit des pauses et des durées (6 paragraphes) :
  01 | 02-03 | 04 « … הַפְּסָלִים, » | 04 « מִלְּבַד … » | 05 | 06 | 11-13
Si un bruitage tombe au mauvais endroit, corriger l'instant dans CUTS.

Usage : python3 mix_v3.py
Sorties : final/avraham-et-les-statues-v3.wav (48 kHz, 24 bits) et .mp3 (320 kbps)
"""
from pathlib import Path

import numpy as np

import mix_v2 as v2
from mix import audible, duration, loudness

HERE = Path(__file__).resolve().parent
NARRATION = HERE / "stems_v3" / "narration_jordan_nimrod_v4.mp3"
FINAL_NAME = "avraham-et-les-statues-v3"
NARRATION_TARGET = -20.0  # LUFS, un seul gain pour toute la narration

# Instants approximatifs des coupes (secondes dans le fichier de Jordan),
# chacun recalé sur le point le plus silencieux à ±0,35 s.
CUTS = {
    "01|02": 4.95,       # fin de 01 : Terah sort
    "03|04": 13.12,      # respiration avant l'action
    "04 fracas": 15.87,  # pause après « וְשָׁבַר אֶת הַפְּסָלִים, » : coup de bâton et fracas
    "04|05": 17.90,      # débris
    "05|06": 20.81,      # Terah revient
    "06|11": 24.78,      # le dialogue s'insère ici
}


def refine(env, hop, t, span=0.35):
    a, b = int((t - span) / hop), int((t + span) / hop)
    return (a + int(np.argmin(env[a:b]))) * hop


def build_timeline(target=None, takes=None, sfx_files=None, crash_keep=2.6, crash_fade=1.6,
                   pause_after_10=1.2):
    """Conduite v3. mix_v4.py la réutilise en changeant prises, bruitages et niveaux :
    target remplace les niveaux de v2.TARGET, takes {"07_terah": chemin} les prises,
    sfx_files {"SFX4": chemin} les bruitages ; crash_keep et crash_fade règlent la
    longueur gardée du fracas après sa première attaque et son fondu de sortie ;
    pause_after_10 le silence entre la dernière réplique d'Avraham et la morale."""
    target = target or v2.TARGET
    takes, sfx_files = takes or {}, sfx_files or {}

    def sfx_file(prefix):
        return sfx_files.get(prefix) or v2.sfx_path(prefix)

    clips = []
    env, hop = v2.envelope_db(NARRATION)
    points = [0.0] + [refine(env, hop, t) for t in CUTS.values()] + [duration(NARRATION)]
    gain = NARRATION_TARGET - loudness(NARRATION)
    segs = list(zip(points, points[1:]))

    def narr(i, at):
        a, b = segs[i]
        c = v2.Clip(NARRATION, f"narration Jordan [{a:.2f}-{b:.2f}]", "vox", at, gain,
                    trim=(a, b), fade_in=0.01, fade_out=0.02)
        clips.append(c)
        return c

    def line(key, name, at):
        path = takes.get(name) or v2.take(name)[0]
        c = v2.Clip(path, name, "vox", at, target[key] - loudness(path))
        clips.append(c)
        return c

    def sfx(prefix, t, **kw):
        p = sfx_file(prefix)
        first, last = audible(p)
        trim = kw.pop("trim", None)
        measured = loudness(p, *(trim or (None, None)))
        c = v2.Clip(p, p.stem, "sfx", t - first, target[prefix] - measured, trim=trim, **kw)
        clips.append(c)
        return c, t, t - first + min(last, c.length)

    # 1. Ouverture : 01, Terah sort, 02-03
    v01 = narr(0, 2.0)
    _, _, door_end = sfx("SFX2", v01.end + 0.15)
    v02 = narr(1, door_end + 0.25)

    # 2. « Avraham prit un bâton et brisa les statues, » | coup + fracas | « sauf la plus grande. »
    a04 = narr(2, v02.end + 0.6)
    _, _, whoosh_end = sfx("SFX3", a04.end + 0.05)
    crash_first, _ = audible(sfx_file("SFX4"))
    _, crash_on, _ = sfx("SFX4", whoosh_end - 0.05, trim=(0, crash_first + crash_keep),
                         fade_out=crash_fade)
    b04 = narr(3, crash_on + 1.15)

    # 3. Débris sous le début de 05, pas de Terah, 06
    _, debris_on, _ = sfx("SFX5", b04.end + 0.05, fade_out=1.5)
    v05 = narr(4, debris_on + 0.8)
    _, _, steps_end = sfx("SFX6", v05.end + 0.35)
    v06 = narr(5, steps_end - 0.15)

    # 4. Dialogue (prises v2)
    v07 = line("07", "07_terah", v06.end + 0.35)
    v08 = line("08", "08_avraham", v07.end + 0.55)
    v09 = line("09", "09_terah", v08.end + 0.35)
    v10 = line("10", "10_avraham", v09.end + 0.9)

    # 5. La morale, puis le carillon
    v11 = narr(6, v10.end + pause_after_10)
    chime, _, _ = sfx("SFX7", v11.end + 0.4)
    total = chime.end + 1.5

    p = sfx_file("SFX1")
    clips.append(v2.Clip(p, p.stem, "amb", 0.0, target["SFX1"] - loudness(p),
                         loop_len=a04.at + 1.0, fade_in=1.5, fade_out=2.0))

    m1, m2 = sfx_file("MUS1"), sfx_file("MUS2")
    m1_len, m2_len = duration(m1), duration(m2)

    def music(path, at, length, fi, fo):
        g = target["MUS"] - loudness(path, 0, length)
        clips.append(v2.Clip(path, path.stem, "mus", at, g, trim=(0, length), fade_in=fi, fade_out=fo))

    music(m1, 0.0, min(m1_len, crash_on + 0.5), 2.0, 1.2)
    m2_at = crash_on - 0.3
    music(m2, m2_at, min(v11.at - 0.2, m2_at + m2_len) - m2_at, 0.3, 1.8)
    music(m1, v11.at - 1.5, min(m1_len - 1.0, total - (v11.at - 1.5)), 2.0, 3.0)

    dips = [(v07.at - 0.6, v07.end + 0.2), (v09.end + 0.1, v10.end + 0.3)]
    swells = [(-1.0, v01.at - 0.5), (chime.at + 0.5, total + 1.0)]
    return clips, total, dips, swells


if __name__ == "__main__":
    v2.main(build_timeline, FINAL_NAME, "conduite-v3.json")
