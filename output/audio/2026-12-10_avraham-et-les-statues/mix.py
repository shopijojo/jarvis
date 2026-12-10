#!/usr/bin/env python3
"""Mixage automatique du conte « Avraham et les statues ».

Prend les stems générés par ElevenLabs (dossier stems/), les normalise un par un,
les place sur la ligne de temps selon la conduite du kit, baisse la musique sous
les voix (ducking par sidechain), puis masterise à -16 LUFS.

Usage : python3 mix.py
Sorties : final/avraham-et-les-statues.wav (48 kHz, 24 bits) et .mp3 (320 kbps)
"""
import json
import re
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
STEMS = HERE / "stems"
OUT = HERE / "final"
SR = 48000
FINAL_NAME = "avraham-et-les-statues"

# Niveau de chaque élément pris seul, en LUFS, avant le mix.
TARGET = {
    "narrateur": -20.0,
    "avraham": -19.5,
    "terah": -18.5,
    "SFX1": -38.0,  # ambiance très discrète
    "SFX2": -27.0,
    "SFX3": -24.0,
    "SFX4": -22.0,
    "SFX5": -27.0,
    "SFX6": -27.0,
    "SFX7": -23.0,
    "MUS": -28.0,  # niveau de base, le ducking retire ~11 dB sous la voix
}


def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True, check=True)


def duration(path):
    out = run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
               "-of", "csv=p=0", str(path)]).stdout
    return float(out.strip())


def loudness(path, start=None, end=None):
    """Loudness intégrée (LUFS) d'un fichier ou d'un extrait."""
    af = []
    if start is not None:
        af.append(f"atrim={start}:{end}")
    af.append("ebur128")
    err = run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(path),
               "-af", ",".join(af), "-f", "null", "-"]).stderr
    summary = err.split("Summary:")[-1]
    return float(re.search(r"I:\s+(-?[\d.]+) LUFS", summary).group(1))


def audible(path, floor_db=-45):
    """Premier et dernier instant où le son dépasse floor_db."""
    err = run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(path), "-af",
               f"silencedetect=n={floor_db}dB:d=0.05", "-f", "null", "-"]).stderr
    total = duration(path)
    starts = [float(x) for x in re.findall(r"silence_start: (-?[\d.]+)", err)]
    ends = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", err)]
    first, last = 0.0, total
    # silence au début
    for s, e in zip(starts, ends + [total]):
        if s <= first + 0.01:
            first = e
        else:
            break
    # silence à la fin (segments contigus fusionnés)
    segs = list(zip(starts, ends + [total] * (len(starts) - len(ends))))
    if segs and segs[-1][1] >= total - 0.02:
        last = segs[-1][0]
        for s, e in reversed(segs[:-1]):
            if e >= last - 0.01:
                last = s
            else:
                break
    return max(0.0, first), min(total, last)


def stem(name):
    matches = sorted(STEMS.glob(f"{name}*.mp3"))
    if not matches:
        raise FileNotFoundError(f"stem manquant : {name}")
    return matches[0]


class Clip:
    def __init__(self, name, bus, at, target, trim=None, fade_in=0.0,
                 fade_out=0.0, loop_len=None, extra=""):
        self.path = stem(name)
        self.name = name
        self.bus = bus
        self.at = at
        self.trim = trim
        self.fade_in = fade_in
        self.fade_out = fade_out
        self.loop_len = loop_len
        self.extra = extra
        if loop_len:
            self.length = loop_len
        elif trim:
            self.length = trim[1] - trim[0]
        else:
            self.length = duration(self.path)
        measured = loudness(self.path, *(trim or (None, None)))
        self.gain = target - measured

    @property
    def end(self):
        return self.at + self.length


def build_timeline():
    clips = []

    def voice(name, at, **kw):
        role = name.split("_")[1]
        c = Clip(name, "vox", at, TARGET[role], **kw)
        clips.append(c)
        return c

    def sfx(name, at, **kw):
        c = Clip(name, "sfx", at, TARGET[name.split("_")[0]], **kw)
        clips.append(c)
        return c

    def sfx_audible_at(name, t, **kw):
        """Place un bruitage pour que son premier son tombe à t."""
        first, last = audible(stem(name))
        c = sfx(name, t - first, **kw)
        return c, t - first + first, t - first + last

    # 1. Ouverture : musique + ambiance, puis Terah sort
    v01 = voice("01_narrateur", 2.0)
    _, _, door_end = sfx_audible_at("SFX2_terah_sort", v01.end + 0.25)
    v02 = voice("02_narrateur", door_end + 0.3)
    v03 = voice("03_narrateur", v02.end + 0.6)

    # 2. Le bâton : la réplique 04 est coupée dans ses pauses naturelles
    #    « …מַקֵּל… » | whoosh | « וְשָׁבַר אֶת הַפְּסָלִים, » | fracas | « מִלְּבַד… »
    p04 = stem("04_narrateur")
    d04 = duration(p04)
    cut1, cut2 = 1.60, 2.72  # milieux des pauses (mots : 1.52→1.68 et 2.64→2.80)
    t04 = v03.end + 0.9
    a = voice("04_narrateur", t04, trim=(0, cut1), fade_out=0.03)
    whoosh, _, _ = sfx_audible_at("SFX3_baton", a.end + 0.05)
    b = voice("04_narrateur", whoosh.end - 0.15, trim=(cut1, cut2), fade_in=0.02, fade_out=0.03)
    # le fracas dure 2,4 s et décroît dès 1,2 s, la voix reprend pendant la retombée
    crash_first, _ = audible(stem("SFX4_statues_brisees"))
    crash, crash_on, _ = sfx_audible_at("SFX4_statues_brisees", b.end + 0.05,
                                        trim=(0, crash_first + 2.4), fade_out=1.2)
    c = voice("04_narrateur", crash_on + 1.5, trim=(cut2, d04), fade_in=0.02)

    # 3. Débris, Terah revient
    _, _, debris_end = sfx_audible_at("SFX5_debris", c.end + 0.15)
    v05 = voice("05_narrateur", debris_end + 0.4)
    _, _, steps_end = sfx_audible_at("SFX6_terah_revient", v05.end + 0.6)
    v06 = voice("06_narrateur", steps_end + 0.3)

    # 4. Le dialogue
    v07 = voice("07_terah", v06.end + 0.45)
    v08 = voice("08_avraham", v07.end + 0.6)
    v09 = voice("09_terah", v08.end + 0.5)
    v10 = voice("10_avraham", v09.end + 1.0)  # 1 s de silence avant

    # 5. La morale
    v11 = voice("11_narrateur", v10.end + 1.3)
    v12 = voice("12_narrateur", v11.end + 0.7)
    v13 = voice("13_narrateur", v12.end + 0.8)
    chime, _, _ = sfx_audible_at("SFX7_fin_magique", v13.end + 0.35)
    total = chime.at + chime.length + 1.5

    # Ambiance sous l'ouverture, jusqu'au bâton
    clips.append(Clip("SFX1_ambiance", "amb", 0.0, TARGET["SFX1"],
                      loop_len=t04 + 1.0, fade_in=1.5, fade_out=2.0))

    # Musique : MUS1 (merveilleux) → MUS2 (suspense) au fracas → MUS1 pour la morale
    mus1_len = duration(stem("MUS1"))
    mus2_len = duration(stem("MUS2"))
    clips.append(Clip("MUS1", "mus", 0.0, TARGET["MUS"],
                      trim=(0, min(mus1_len, crash_on + 0.5)), fade_in=2.0, fade_out=1.2))
    mus2_end = min(v11.at - 0.2, crash_on - 0.3 + mus2_len)
    clips.append(Clip("MUS2", "mus", crash_on - 0.3, TARGET["MUS"],
                      trim=(0, mus2_end - (crash_on - 0.3)), fade_in=0.3, fade_out=1.8))
    reprise = min(mus1_len - 1.0, total - (v11.at - 1.5))
    clips.append(Clip("MUS1", "mus", v11.at - 1.5, TARGET["MUS"],
                      trim=(0, reprise), fade_in=2.0, fade_out=3.0))

    # Creux de musique : presque coupée avant le cri (07) et avant la réplique 10
    dips = [(v07.at - 0.6, v07.end + 0.2), (v09.end + 0.1, v10.end + 0.3)]
    return clips, total, dips


def clip_chain(i, c):
    f = []
    if c.loop_len:
        f.append(f"atrim=0:{c.loop_len:.3f}")
    elif c.trim:
        f.append(f"atrim={c.trim[0]:.3f}:{c.trim[1]:.3f}")
    f += ["asetpts=PTS-STARTPTS", f"aresample={SR}",
          "aformat=sample_fmts=fltp:channel_layouts=stereo", f"volume={c.gain:.2f}dB"]
    if c.fade_in:
        f.append(f"afade=t=in:st=0:d={c.fade_in}")
    if c.fade_out:
        f.append(f"afade=t=out:st={max(0, c.length - c.fade_out):.3f}:d={c.fade_out}")
    ms = int(round(c.at * 1000))
    f.append(f"adelay={ms}:all=1")
    return f"[{i}:a]" + ",".join(f) + f"[c{i}]"


def dip_expr(dips, depth=0.12, ramp=0.4):
    """Expression de volume : 1 partout, `depth` dans les creux, rampes douces."""
    parts = []
    for a, b in dips:
        win = f"clip((t-{a - ramp:.3f})/{ramp},0,1)*clip(({b + ramp:.3f}-t)/{ramp},0,1)"
        parts.append(f"(1-{1 - depth}*{win})")
    return "*".join(parts) if parts else "1"


def main():
    OUT.mkdir(exist_ok=True)
    clips, total, dips = build_timeline()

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
        f"[mus]volume='{dip_expr(dips)}':eval=frame[musd]",
        "[musd][voxsc]sidechaincompress=threshold=0.01:ratio=4:attack=20:release=600:knee=4[musduck]",
        "[vox1][sfx][amb][musduck]amix=inputs=4:normalize=0:dropout_transition=0,"
        f"apad,atrim=0:{total:.3f}[pre]",
    ]

    premix = OUT / "_premix.wav"
    run(["ffmpeg", "-y", "-hide_banner", *inputs, "-filter_complex", ";".join(graph),
         "-map", "[pre]", "-ar", str(SR), "-c:a", "pcm_f32le", str(premix)])

    # Mastering EBU R128 en deux passes : -16 LUFS, crête vraie -1 dBTP
    err = run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(premix), "-af",
               "loudnorm=I=-16:TP=-1.0:LRA=11:print_format=json", "-f", "null", "-"]).stderr
    m = json.loads(err[err.rindex("{"):err.rindex("}") + 1])
    ln = ("loudnorm=I=-16:TP=-1.0:LRA=11:linear=true:"
          f"measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
          f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:"
          f"offset={m['target_offset']}")
    wav = OUT / f"{FINAL_NAME}.wav"
    mp3 = OUT / f"{FINAL_NAME}.mp3"
    run(["ffmpeg", "-y", "-hide_banner", "-i", str(premix), "-af", ln, "-ar", str(SR),
         "-c:a", "pcm_s24le", str(wav)])
    run(["ffmpeg", "-y", "-hide_banner", "-i", str(wav), "-c:a", "libmp3lame",
         "-b:a", "320k", str(mp3)])
    premix.unlink()

    # Conduite réelle, pour vérifier ou retoucher
    cue = [{"element": c.name + (f" [{c.trim[0]:.2f}-{c.trim[1]:.2f}]" if c.trim and c.bus == "vox" else ""),
            "debut": round(c.at, 2), "fin": round(c.end, 2), "gain_db": round(c.gain, 1)}
           for c in sorted(clips, key=lambda c: c.at)]
    (OUT / "conduite.json").write_text(json.dumps(cue, ensure_ascii=False, indent=2))
    print(f"Durée : {total:.1f} s")
    for row in cue:
        print(f"{row['debut']:6.2f} → {row['fin']:6.2f}  {row['gain_db']:+5.1f} dB  {row['element']}")


if __name__ == "__main__":
    main()
