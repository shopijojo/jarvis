#!/usr/bin/env python3
"""Mixage v4 du conte « Avraham et les statues » : corrections après l'écoute Gemini de la v3.

Même conduite que la v3 (narration de Jordan, répliques d'Avraham inchangées), avec :
  - Terah refait : même voix (Erez), tags plus sobres [upset] / [frustrated],
    prises choisies par Gemini parmi 4 par réplique (transcriptions/choix_terah_gemini.md) ;
  - SFX4 refait : statues en argile qui se brisent (l'ancien sonnait comme du bois) ;
  - SFX6 refait : porte courte sans grincement puis pas (l'ancien faisait film d'horreur),
    bruitages choisis par Gemini parmi 4 (transcriptions/choix_bruitages_gemini.md) ;
  - musique plus présente : -29 LUFS au lieu de -36, avec un ducking un peu plus marqué
    (ratio 3 au lieu de 2) pour qu'elle s'efface sous les voix. Résultat mesuré
    (mesure_ecarts.py) : +5 dB dans les pauses, +2,4 dB sous les voix, écart voix/musique
    médian 21,9 dB, jamais moins de 15 dB sur une phrase.

Usage : python3 mix_v4.py
Sorties : final/avraham-et-les-statues-v4.wav (48 kHz, 24 bits) et .mp3 (320 kbps)
"""
from pathlib import Path

import mix_v2 as v2
import mix_v3 as v3

HERE = Path(__file__).resolve().parent
FINAL_NAME = "avraham-et-les-statues-v4"
MUS_V4 = -29.0  # LUFS (v2 et v3 : -36)
DUCK = "sidechaincompress=threshold=0.03:ratio=3:attack=80:release=1200:knee=8"  # v2/v3 : 0.05, ratio 2

TAKES = {
    "07_terah": HERE / "stems_v3" / "takes" / "07_terah_erez_b.mp3",
    "09_terah": HERE / "stems_v3" / "takes" / "09_terah_erez_b.mp3",
}
SFX_FILES = {
    "SFX4": HERE / "stems_v3" / "sfx" / "SFX4_argile_b.mp3",
    "SFX6": HERE / "stems_v3" / "sfx" / "SFX6_porte_a.mp3",
}
# Le fracas d'argile est plus dense que l'ancien : à niveau moyen égal ses crêtes sont
# 6 dB plus basses. -20,5 LUFS (au lieu de -23) lui rend l'impact du moment clé.
# Terah : les nouvelles prises sont sobres, +1 dB au-dessus de la narration suffit
# (v2/v3 : -18 et -17,5 ; Gemini trouvait l'attaque trop forte à -18).
TARGET = {**v2.TARGET, "MUS": MUS_V4, "SFX4": -20.5, "07": -19.0, "09": -19.0}


def build_timeline():
    # Le nouveau fracas est court : 2,4 s gardées après l'attaque, fondu de 0,6 s.
    return v3.build_timeline(TARGET, TAKES, SFX_FILES, crash_keep=2.4, crash_fade=0.6)


if __name__ == "__main__":
    v2.main(build_timeline, FINAL_NAME, "conduite-v4.json", duck=DUCK)
