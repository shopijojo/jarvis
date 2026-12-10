#!/usr/bin/env python3
"""Mixage v2 du conte « Avraham et les statues » : version plus naturelle.

Différences avec mix.py (v1) :
- La narration vient de 3 longs passages générés d'un seul tenant (01-03, 04-06,
  11-13) au lieu de 9 répliques isolées : l'intonation enchaîne d'une phrase à
  l'autre. On ne coupe que dans de vrais silences, trouvés dans l'audio.
- Un passage garde un seul gain : ses nuances internes (plus doux, plus fort)
  sont conservées au lieu d'être aplaties réplique par réplique.
- Les bruitages chevauchent la voix (le fracas tombe dans le « … » et la voix
  reprend sur sa retombée) au lieu de couper la phrase en trois.
- Musique en tapis stable, plus bas, avec un ducking doux (v1 la baissait de
  20 à 30 dB sous chaque phrase puis la remontait dans chaque pause : effet de pompe).

Usage : python3 mix_v2.py
Sorties : final/avraham-et-les-statues-v2.wav (48 kHz, 24 bits) et .mp3 (320 kbps)
"""
import json
import re
import subprocess
import unicodedata
from pathlib import Path

import numpy as np

from mix import SR, audible, clip_chain, dip_expr, duration, loudness, run

HERE = Path(__file__).resolve().parent
TAKES = HERE / "stems_v2" / "takes"
WORDS = json.loads((HERE / "stems_v2" / "words.json").read_text())
STEMS_V1 = HERE / "stems"  # bruitages et musiques réutilisés tels quels
OUT = HERE / "final"
FINAL_NAME = "avraham-et-les-statues-v2"

# Prise retenue pour chaque élément (2 prises par élément, a ou b).
# Pour essayer l'autre prise : changer la lettre et relancer le script.
CHOICE = {
    "NA_narrateur_01-03": "a",  # pause plus longue avant « רַק הַקָּדוֹשׁ בָּרוּךְ הוּא »
    "NB_narrateur_04-06": "a",  # vraie pause sur « אֶת הַמַּקֵּל… »
    "NC_narrateur_11-13": "b",  # respire après « יְלָדִים יְקָרִים, »
    "07_terah": "a",
    "08_avraham": "a",
    "09_terah": "a",  # la plus énervée des deux (1,5 dB plus forte)
    "10_avraham": "b",  # vrai silence sur « אוֹזְנֶיךָ… », l'autre prise est bruitée
}

# Niveau visé en LUFS. Narration : un gain par passage entier.
# Dialogue : un niveau par réplique, choisi selon l'intention de jeu.
TARGET = {
    "NA": -20.0, "NB": -20.0, "NC": -20.5,
    "07": -18.0,  # stupeur
    "08": -20.0,  # calme, innocent
    "09": -17.5,  # colère
    "10": -21.0,  # doux mais ferme
    "SFX1": -38.0, "SFX2": -27.0, "SFX3": -25.0, "SFX4": -23.0,
    "SFX5": -31.0, "SFX6": -27.0, "SFX7": -23.0,
    "MUS": -36.0,  # tapis stable : léger ducking seulement, remonté en intro et en fin
}
MUS_BOOST = 2.0  # ×2 (+6 dB) sur l'intro et la fin, quand personne ne parle
DUCK = "sidechaincompress=threshold=0.05:ratio=2:attack=80:release=1200:knee=8"


def take(name):
    return TAKES / f"{name}_{CHOICE[name]}.mp3", WORDS[f"{name}_{CHOICE[name]}"]["words"]


def sfx_path(prefix):
    return next(iter(sorted(STEMS_V1.glob(f"{prefix}*.mp3"))))


def bare(text):
    """Mot hébreu sans voyelles ni ponctuation, pour le retrouver dans la liste."""
    t = "".join(ch for ch in unicodedata.normalize("NFD", text)
                if not ("֑" <= ch <= "ׇ"))
    return re.sub(r"[^א-ת]", "", t)


def envelope_db(path, hop=0.01):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-ac", "1", "-ar",
                          "16000", "-f", "f32le", "-"], capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.float32)
    n = int(16000 * hop)
    k = len(x) // n
    rms = np.sqrt((x[:k * n].reshape(k, n) ** 2).mean(1) + 1e-12)
    return 20 * np.log10(rms), hop


def cut_points(path, words, cuts):
    """Pour chaque mot de `cuts` (cherchés dans l'ordre du texte), l'instant le
    plus silencieux entre ce mot et le suivant."""
    ws = [w for w in words if not w["text"].startswith("[")]
    env, hop = envelope_db(path)
    points, i = [], 0
    for word in cuts:
        i = next(j for j in range(i, len(ws)) if bare(ws[j]["text"]) == word)
        lo, hi = ws[i]["end"] - 0.2, ws[i + 1]["start"] + 0.08
        a, b = int(lo / hop), int(hi / hop)
        points.append((a + int(np.argmin(env[a:b]))) * hop)
        i += 1
    return points


class Clip:
    def __init__(self, path, name, bus, at, gain, trim=None, fade_in=0.0,
                 fade_out=0.0, loop_len=None):
        self.path, self.name, self.bus, self.at = path, name, bus, at
        self.trim, self.fade_in, self.fade_out, self.loop_len = trim, fade_in, fade_out, loop_len
        self.gain = gain
        if loop_len:
            self.length = loop_len
        elif trim:
            self.length = trim[1] - trim[0]
        else:
            self.length = duration(path)

    @property
    def end(self):
        return self.at + self.length


def build_timeline():
    clips = []

    def passage(key, name, cuts):
        """Découpe un passage aux silences donnés ; un seul gain pour tout le passage."""
        path, words = take(name)
        gain = TARGET[key] - loudness(path)
        points = [0.0] + cut_points(path, words, cuts) + [duration(path)]
        return [(path, f"{name} [{a:.2f}-{b:.2f}]", gain, (a, b))
                for a, b in zip(points, points[1:])]

    def place(seg, at):
        path, label, gain, trim = seg
        c = Clip(path, label, "vox", at, gain, trim=trim, fade_in=0.01, fade_out=0.02)
        clips.append(c)
        return c

    def line(key, name, at):
        path, _ = take(name)
        c = Clip(path, name, "vox", at, TARGET[key] - loudness(path))
        clips.append(c)
        return c

    def sfx(prefix, t, **kw):
        """Place un bruitage pour que son premier son tombe à t. Renvoie (clip, début, fin audibles)."""
        p = sfx_path(prefix)
        first, last = audible(p)
        trim = kw.pop("trim", None)
        measured = loudness(p, *(trim or (None, None)))
        c = Clip(p, p.stem, "sfx", t - first, TARGET[prefix] - measured, trim=trim, **kw)
        clips.append(c)
        return c, t, t - first + min(last, c.length)

    na = passage("NA", "NA_narrateur_01-03", ["במקומו"])
    nb = passage("NB", "NB_narrateur_04-06", ["מקל", "ביותר", "הגדול"])
    nc = passage("NC", "NC_narrateur_11-13", [])

    # 1. Ouverture : 01, Terah sort, 02-03 d'un seul tenant
    v01 = place(na[0], 2.0)
    _, _, door_end = sfx("SFX2", v01.end + 0.15)
    v02 = place(na[1], door_end + 0.25)

    # 2. « Avraham prit un bâton… » : le coup et le fracas tombent dans le « … »,
    #    la voix reprend « et brisa les statues » sur la retombée du fracas.
    b1 = place(nb[0], v02.end + 0.9)
    _, _, whoosh_end = sfx("SFX3", b1.end + 0.05)
    crash_first, _ = audible(sfx_path("SFX4"))
    _, crash_on, _ = sfx("SFX4", whoosh_end - 0.05, trim=(0, crash_first + 2.6), fade_out=1.6)
    b2 = place(nb[1], crash_on + 1.15)

    # 3. Débris sous le début de 05, pas de pas de Terah, 06
    _, debris_on, _ = sfx("SFX5", b2.end + 0.05, fade_out=1.5)
    b3 = place(nb[2], debris_on + 0.8)
    _, _, steps_end = sfx("SFX6", b3.end + 0.35)
    b4 = place(nb[3], steps_end - 0.15)

    # 4. Dialogue : enchaînements serrés, un temps avant la réplique finale d'Avraham
    v07 = line("07", "07_terah", b4.end + 0.35)
    v08 = line("08", "08_avraham", v07.end + 0.55)
    v09 = line("09", "09_terah", v08.end + 0.35)
    v10 = line("10", "10_avraham", v09.end + 0.9)

    # 5. La morale, d'un seul tenant, puis le carillon
    v11 = place(nc[0], v10.end + 1.2)
    chime, _, _ = sfx("SFX7", v11.end + 0.4)
    total = chime.end + 1.5

    # Ambiance sous l'ouverture, jusqu'au bâton
    p = sfx_path("SFX1")
    clips.append(Clip(p, p.stem, "amb", 0.0, TARGET["SFX1"] - loudness(p),
                      loop_len=b1.at + 1.0, fade_in=1.5, fade_out=2.0))

    # Musique : MUS1 → MUS2 au fracas → MUS1 pour la morale
    m1, m2 = sfx_path("MUS1"), sfx_path("MUS2")
    m1_len, m2_len = duration(m1), duration(m2)

    def music(path, at, length, fi, fo):
        g = TARGET["MUS"] - loudness(path, 0, length)
        clips.append(Clip(path, path.stem, "mus", at, g, trim=(0, length), fade_in=fi, fade_out=fo))

    music(m1, 0.0, min(m1_len, crash_on + 0.5), 2.0, 1.2)
    m2_at = crash_on - 0.3
    music(m2, m2_at, min(v11.at - 0.2, m2_at + m2_len) - m2_at, 0.3, 1.8)
    music(m1, v11.at - 1.5, min(m1_len - 1.0, total - (v11.at - 1.5)), 2.0, 3.0)

    # Creux : musique presque coupée sur le cri (07) et autour de la réplique 10
    dips = [(v07.at - 0.6, v07.end + 0.2), (v09.end + 0.1, v10.end + 0.3)]
    swells = [(-1.0, v01.at - 0.5), (chime.at + 0.5, total + 1.0)]
    return clips, total, dips, swells


def music_env(dips, swells):
    return f"{dip_expr(dips)}*{dip_expr(swells, depth=MUS_BOOST, ramp=1.0)}"


def main(build=None, final_name=FINAL_NAME, cue_name="conduite-v2.json", duck=DUCK):
    """Rend le mix. mix_v3.py et mix_v4.py réutilisent cette fonction (conduite, ducking)."""
    OUT.mkdir(exist_ok=True)
    clips, total, dips, swells = (build or build_timeline)()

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
        bus("vox"), bus("sfx"), bus("amb"), bus("mus"),
        "[vox]asplit=2[vox1][voxsc]",
        f"[mus]volume='{music_env(dips, swells)}':eval=frame[musd]",
        # ducking doux et lent : la musique reste un tapis, elle ne « pompe » pas
        f"[musd][voxsc]{duck}[musduck]",
        "[vox1][sfx][amb][musduck]amix=inputs=4:normalize=0:dropout_transition=0,"
        f"apad,atrim=0:{total:.3f}[pre]",
    ]

    premix = OUT / f"_premix_{final_name}.wav"
    run(["ffmpeg", "-y", "-hide_banner", *inputs, "-filter_complex", ";".join(graph),
         "-map", "[pre]", "-ar", str(SR), "-c:a", "pcm_f32le", str(premix)])

    err = run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(premix), "-af",
               "loudnorm=I=-16:TP=-1.0:LRA=11:print_format=json", "-f", "null", "-"]).stderr
    m = json.loads(err[err.rindex("{"):err.rindex("}") + 1])
    ln = ("loudnorm=I=-16:TP=-1.0:LRA=11:linear=true:"
          f"measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
          f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:"
          f"offset={m['target_offset']}")
    wav = OUT / f"{final_name}.wav"
    mp3 = OUT / f"{final_name}.mp3"
    run(["ffmpeg", "-y", "-hide_banner", "-i", str(premix), "-af", ln, "-ar", str(SR),
         "-c:a", "pcm_s24le", str(wav)])
    run(["ffmpeg", "-y", "-hide_banner", "-i", str(wav), "-c:a", "libmp3lame",
         "-b:a", "320k", str(mp3)])
    premix.unlink()

    cue = [{"element": c.name, "debut": round(c.at, 2), "fin": round(c.end, 2),
            "gain_db": round(c.gain, 1)} for c in sorted(clips, key=lambda c: c.at)]
    (OUT / cue_name).write_text(json.dumps(cue, ensure_ascii=False, indent=2))
    print(f"Durée : {total:.1f} s")
    for row in cue:
        print(f"{row['debut']:6.2f} → {row['fin']:6.2f}  {row['gain_db']:+5.1f} dB  {row['element']}")


if __name__ == "__main__":
    main()
