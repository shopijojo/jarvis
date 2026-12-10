#!/usr/bin/env python3
"""Mixage v5 du conte « Avraham et les statues » : la réplique 10 d'Avraham refaite.

Même mix que la v4. Seule la réplique 10 change : « יִשְׁמְעוּ אוֹזְנֶיךָ, מַה שֶּׁפִּיךָ אוֹמֵר! »
est une remontrance qui met Terah face à sa propre contradiction et le laisse sans
réponse. En v4 elle était chuchotée et grave, comme une autre voix que la réplique 08.

Même voix (Dorian), tags [confident] [pointedly], sans points de suspension (ils
provoquaient le chuchotement). 4 prises : 2 de la réplique seule, 2 des répliques
08 et 10 d'un seul tenant. Gemini a écouté chacune dans le dialogue 08, 09, 10 et
retient la réplique seule, prise b : 4,5/5, même voix qu'en 08, ferme et posée
(transcriptions/choix_avraham_gemini.md). Les prises d'un seul tenant sonnaient criées.

Niveau : -20 LUFS comme la réplique 08 (-21 en v4, quand elle était douce).
Silence après la réplique : 2,2 s au lieu de 1,2 s, le temps que la remarque porte et que
Terah reste sans réponse (Gemini trouvait 1,8 s encore un peu court).

Usage : python3 mix_v5.py
Sorties : final/avraham-et-les-statues-v5.wav (48 kHz, 24 bits) et .mp3 (320 kbps)
"""
from pathlib import Path

import mix_v2 as v2
import mix_v3 as v3
import mix_v4 as v4

HERE = Path(__file__).resolve().parent
FINAL_NAME = "avraham-et-les-statues-v5"
TAKES = {**v4.TAKES, "10_avraham": HERE / "stems_v5" / "takes" / "10_avraham_seule_b.mp3"}
TARGET = {**v4.TARGET, "10": -20.0}
DUCK = v4.DUCK


def build_timeline():
    return v3.build_timeline(TARGET, TAKES, v4.SFX_FILES, crash_keep=2.4, crash_fade=0.6,
                             pause_after_10=2.2)


if __name__ == "__main__":
    v2.main(build_timeline, FINAL_NAME, "conduite-v5.json", duck=DUCK)
