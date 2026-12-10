# Avraham et les statues (conte audio)

Conte pour enfants en hébreu, produit automatiquement depuis le kit ElevenLabs (Claude Doc « Kit ElevenLabs – Avraham et les statues »).

- **Écouter (v5, réplique 10 d'Avraham refaite) :** `final/avraham-et-les-statues-v5.mp3` (1 min 18, 320 kbps, -16 LUFS, crête -1 dBTP)
- v4 (Terah, fracas, porte et musique corrigés) : `final/avraham-et-les-statues-v4.mp3` (1 min 17)
- v3 (narration de Jordan, reste de la v2) : `final/avraham-et-les-statues-v3.mp3` (1 min 18)
- v2 (narration générée par Claude en 3 passages) : `final/avraham-et-les-statues-v2.mp3` (1 min 25)
- v1 (réplique par réplique) : `final/avraham-et-les-statues.mp3` (1 min 19)
- **Flow ElevenLabs** (toutes les prises, modifiable) : https://elevenlabs.io/app/flows/NZgJRv7pThXYq6NvZsy9
- **Coût :** environ 5 850 crédits sur 40 000 (forfait Starter) jusqu'à la v3, dont 1 150 pour les voix v2 ; Scribe 82 crédits ; corrections v4 environ 240 crédits (8 prises de Terah, 8 bruitages) ; v5 environ 220 crédits (4 prises d'Avraham)

## Version 5 : la remontrance d'Avraham

En v4, la réplique 10 d'Avraham était chuchotée et grave, comme une autre voix que sa réplique 08. Or « יִשְׁמְעוּ אוֹזְנֶיךָ, מַה שֶּׁפִּיךָ אוֹמֵר » est une remontrance : Avraham met son père face à sa propre contradiction et le laisse sans réponse.

- Même voix (Dorian), tags `[confident] [pointedly]`, sans les points de suspension qui provoquaient le chuchotement.
- 4 prises : 2 de la réplique seule, 2 des répliques 08 et 10 générées d'un seul tenant puis coupées dans la pause (`stems_v5/takes/`).
- Gemini a écouté chaque prise dans le petit dialogue 08, 09, 10 (`transcriptions/choix_avraham_gemini.md`) : la réplique seule, prise b, l'emporte (4,5/5, même voix qu'en 08, ferme et posée) ; les prises d'un seul tenant sonnaient criées.
- Niveau -20 LUFS comme la réplique 08 ; silence de 2,2 s (au lieu de 1,2) avant la morale, pour que Terah reste sans réponse.

Écoute Gemini de la v5 (`transcriptions/ecoute_gemini_v5.md`) : Avraham 3/5 (2 en v4), mix 4/5 (3), narrateur 4,5, Terah 4. Il se contredit en partie : écoutée dans le mix complet, il trouve la réplique 10 un peu sèche et d'un timbre légèrement différent de la 08, alors qu'en comparaison il la jugeait raccord. À trancher à l'oreille. Autre prise possible : `10_avraham_seule_a.mp3` (3,5/5, intonation un peu plus haute), à mettre dans `TAKES` de `mix_v5.py`.

## Version 4 : corrections après l'écoute Gemini

Jordan a choisi trois corrections parmi celles proposées après l'écoute de la v3 (narration et Avraham inchangés). `mix_v4.py` reprend la conduite de la v3 et ne change que :

| Problème relevé en v3 | Correction en v4 |
| --- | --- |
| Terah surjoué, nasal, criard (Gemini : 2,5/5) | Même voix (Erez), tags plus sobres `[upset]` et `[frustrated]`, 4 prises par réplique (Erez et Herzl). Gemini a classé les 10 prises avec les anciennes en référence : Erez b pour 07 et 09, 4/5 chacune contre 2 et 1,5 pour les anciennes (`transcriptions/choix_terah_gemini.md`). Niveau ramené à 1 dB au-dessus de la narration. |
| Fracas qui sonne comme du bois (SFX4) | Nouveau bruitage « statues d'argile qui se brisent », 4 variantes, Gemini retient la b (4,5/5 contre 1/5). 2,4 s gardées, remonté à -20,5 LUFS car plus dense que l'ancien. |
| Porte de Terah qui grince longtemps, ambiance film d'horreur (SFX6) | Nouveau bruitage « porte courte sans grincement puis trois pas », 4 variantes, Gemini retient la a (4,5/5 contre 1,5/5) (`transcriptions/choix_bruitages_gemini.md`). |
| Musique jugée absente (en fait 22 à 25 dB sous la voix) | -29 LUFS au lieu de -36 et ducking un peu plus marqué (ratio 3 au lieu de 2) : +5 dB dans les pauses, +2,4 dB sous les voix. Écart voix / musique médian 21,9 dB (kit : 18 à 22), jamais moins de 15 dB sur une phrase. |

Écoute Gemini de la v4 (`transcriptions/ecoute_gemini_v4.md`) : narrateur 4/5 (3,5 en v3), Terah 3,5 (2,5), bruitages 4 (2), musique 4 (jugée absente en v3), mix 3 (2), Avraham 2 (1,5). En comparaison directe, il préfère la v4 (`transcriptions/comparaison_v3_v4_gemini.md`).

Reste à traiter, si Jordan le souhaite : Avraham change de couleur entre la réplique 08 (voix claire, jeune) et la réplique 10 (chuchotée, grave) ; la narration dit « וְתָמִיד רוֹצֶה » au lieu de « וְרוֹצֶה » à la phrase 13.

## Version 3 : la narration de Jordan

Jordan a généré lui-même toute la narration d'un seul tenant sur ElevenLabs (voix Nimrod, Eleven v4, stabilité 0,5, similarité 0,75) : `stems_v3/narration_jordan_nimrod_v4.mp3`, 43,6 s. `mix_v3.py` la place à la place de la narration v2, avec un seul gain sur toute sa durée, et garde tout le reste de la v2 (répliques de Terah et d'Avraham, bruitages, musique, réglages).

Le fichier n'a pas de minutage mot par mot : il est coupé dans ses silences, aux instants de `CUTS` en haut de `mix_v3.py`. Le découpage a été déduit des pauses et des durées, pas d'une écoute : 01 | 02-03 | 04 jusqu'à « הַפְּסָלִים, » | fracas | « מִלְּבַד… » | 05 | 06 | dialogue | 11-13. Si un bruitage tombe au mauvais endroit, corriger l'instant correspondant et relancer `python3 mix_v3.py`.

## Faire écouter par Gemini

Gemini (Google) sait écouter l'audio : `ecoute_gemini.py` lui envoie un fichier avec le script et une grille d'écoute (déroulé minuté, problèmes, notes de naturel, 3 corrections prioritaires).

```bash
python3 ecoute_gemini.py final/avraham-et-les-statues-v3.mp3
python3 ecoute_gemini.py final/x.mp3 --question "Le fracas couvre-t-il la voix ?"
python3 ecoute_gemini.py final/v2.mp3 --compare final/v3.mp3
python3 ecoute_gemini.py prise1.mp3 prise2.mp3 prise3.mp3 --question "Classe ces prises…"
```

Avec plusieurs fichiers, chacun est annoncé à Gemini par son nom : c'est ainsi qu'ont été choisies les prises de Terah et les bruitages de la v4.

La clé Gemini est enregistrée dans les réglages de l'environnement Claude Code (jamais dans le code). Offre gratuite : modèles Flash seulement, Google peut utiliser les fichiers envoyés pour améliorer ses produits. Le script bascule sur un autre modèle Flash si l'un est saturé.

Fiabilité : c'est un deuxième avis, pas une vérité. Sur la v3, son déroulé tombait à 1 s près de la conduite réelle et il a repéré un mot ajouté (confirmé par un second modèle), mais il a affirmé « aucune musique » alors qu'elle est présente, 20 à 24 dB sous la voix (donc très discrète). Écoute complète : `transcriptions/ecoute_gemini_v3.md`. En comparaison de deux versions (`--compare`), il lui arrive de mélanger A et B ou de nier un élément qu'il avait entendu seul (la musique tendue, l'ambiance) : pour juger un détail, mieux vaut une écoute simple ou une question précise.

## Mesurer le mix sans l'écouter

`mesure_ecarts.py` rend séparément la voix et la musique (après ducking) d'une conduite et donne l'écart voix / musique phrase par phrase, ainsi que la crête de chaque bruitage :

```bash
python3 mesure_ecarts.py mix_v4
```

## Vérifier ce qui est dit (Scribe)

Claude ne peut pas écouter l'audio. Pour vérifier les mots réellement prononcés, on fait transcrire l'audio par Scribe (ElevenLabs) et on compare avec le script :

```bash
python3 verif_transcription.py transcriptions/dialogue_prevu.txt transcriptions/dialogue_v3_scribe.json
```

Le script signale les mots manquants, ajoutés ou différents (l'orthographe sans voyelles et les lettres finales sont tolérées) et les mots anormalement longs.

**Piège :** Scribe appliqué directement sur une voix générée par ElevenLabs ne transcrit pas : il renvoie le texte d'origine (avec voyelles et tags, 0 crédit). Il faut d'abord faire passer l'audio par une étape « script » du flow (nœud *Dialogue bout à bout (pour écoute Scribe)*) qui crée un nouveau fichier. Coût mesuré : 82 crédits pour 15 s d'audio (environ 5,5 crédits par seconde).

Résultat sur le dialogue de la v3 (répliques 07 à 10) : 26 mots sur 26 conformes, hébreu détecté à 99,99 %. Narration de Jordan, transcrite par Gemini (`transcriptions/narration_jordan_gemini.txt`) : 99 mots sur 100 conformes, un mot ajouté à la phrase 13 (« וְתָמִיד רוֹצֶה » au lieu de « וְרוֹצֶה »).

## Version 2 : ce qui a changé

La v1 sonnait peu naturelle. Causes identifiées et corrections :

| Problème en v1 | Correction en v2 |
| --- | --- |
| Chaque réplique du narrateur générée seule : l'intonation repart de zéro à chaque phrase | 3 longs passages générés d'un seul tenant (01-03, 04-06, 11-13) avec le modèle Eleven v4, coupés seulement dans de vrais silences repérés dans l'audio |
| Un tag d'émotion sur chaque ligne, souvent composé (« softly, with reverence ») : surjeu | Tags simples et seulement là où le ton change (5 pour la narration au lieu de 9) |
| Chaque réplique normalisée seule : nuances aplaties | Un seul gain par passage de narration ; pour le dialogue, un niveau par intention (colère plus fort, réplique finale d'Avraham plus douce) |
| Réplique 04 coupée en trois autour du whoosh et du fracas | Une seule coupe, dans le « … » : le coup et le fracas y tombent, la voix reprend sur la retombée |
| Musique baissée de 20 à 30 dB sous chaque phrase puis remontée dans chaque pause (effet de pompe, environ 14 dB de va-et-vient) | Tapis musical stable et plus bas, ducking doux (environ 3 dB de va-et-vient), remonté seulement en intro et en fin |

Prises retenues (2 par élément dans `stems_v2/takes/`) : voir `CHOICE` en haut de `mix_v2.py`. Le choix s'est fait sur mesures (vraies pauses aux points de suspension, absence de bruit dans les silences, rythme des mots) et non à l'écoute : si une prise sonne mal, changer sa lettre (a ou b) et relancer `python3 mix_v2.py`.

Écart voix / musique mesuré en v2 : 18 à 25 dB selon les passages (le kit demande 18 à 22), musique quasi coupée sur le cri de Terah et autour de la réplique 10.

## Voix utilisées (bibliothèque ElevenLabs, hébreu natif ; v1 en Eleven v3, v2 en Eleven v4)

| Personnage | Voix | voice_id |
| --- | --- | --- |
| Narrateur | Nimrod, Warm & Confident | ZiofZHcEBTn5sRySe5h8 |
| Avraham | Dorian, Expressive Young man | PBHwEnXdzx0yfhIO2UCH |
| Terah | Erez, Natural Israeli Hebrew | AZzja2JCoYeMe9vDQBll |

Aucune voix n'a été créée par Voice Design : les voix natives de la bibliothèque évitent l'accent étranger. Terah n'a pas de voix « âgée » dans la bibliothèque hébraïque, d'où Erez (âge moyen).

## Contenu du dossier

- `stems/` : v1, la prise retenue pour chaque réplique, et les bruitages et musiques (réutilisés en v2) ; `manifest.tsv` donne l'id de génération ElevenLabs de chacun
- `stems_v3/` : la narration générée par Jordan (v3) ; `stems_v3/takes/` les 8 prises de Terah v4 et `stems_v3/sfx/` les 8 bruitages v4 (SFX4 argile, SFX6 porte)
- `stems_v5/takes/` : les 4 prises de la réplique 10 d'Avraham (v5) ; les prises d'un seul tenant sont aussi coupées en 08 et 10 (fichiers `.flac`)
- `stems_v2/takes/` : les 2 prises de chaque élément de voix v2 ; `stems_v2/words.json` : le minutage mot par mot de chaque prise
- `mix.py` : le mixage v1 ; `mix_v2.py` : le mixage v2 ; `mix_v3.py` : le mixage v3 ; `mix_v4.py` : le mixage v4 ; `mix_v5.py` : le mixage v5 (chacun réutilise les fonctions du précédent) ; `mesure_ecarts.py` : mesure des écarts voix / musique
- `verif_transcription.py` et `transcriptions/` : contrôle des mots prononcés (voir plus haut)
- `final/conduite.json`, `conduite-v2.json`, `conduite-v3.json`, `conduite-v4.json` et `conduite-v5.json` : la conduite réelle, avec le temps de début de chaque élément

## Choix de mixage (v1)

- Chaque élément est normalisé seul (narrateur -20 LUFS, Avraham -19,5, Terah -18,5) puis placé à la suite avec des pauses naturelles.
- La réplique 04 est coupée dans ses deux pauses : « …מַקֵּל… » | whoosh | « וְשָׁבַר אֶת הַפְּסָלִים, » | fracas | « מִלְּבַד… ».
- Musique : MUS1 en ouverture, MUS2 (suspense) dès le fracas, retour de MUS1 pour la morale à partir de la réplique 11.
- La musique baisse automatiquement sous les voix (19 à 30 dB d'écart selon les répliques) et remonte dans les pauses. Elle est presque coupée avant le cri de Terah (07) et pendant la seconde de silence avant la réplique 10.

## Refaire le mix

v5 : changer la prise de la réplique 10 dans `TAKES`, son niveau dans `TARGET` ou le silence qui la suit (`pause_after_10`) dans `mix_v5.py`, puis :

```bash
python3 mix_v5.py
```

v4 : changer une prise dans `TAKES`, un bruitage dans `SFX_FILES` ou un niveau dans `TARGET` en haut de `mix_v4.py`, puis :

```bash
python3 mix_v4.py
```

v3 : ajuster `CUTS` ou `NARRATION_TARGET` en haut de `mix_v3.py`, puis :

```bash
python3 mix_v3.py
```

v2 : changer une prise dans `CHOICE` (ou un niveau dans `TARGET`) en haut de `mix_v2.py`, puis :

```bash
python3 mix_v2.py
```

v1 : remplacer un fichier dans `stems/` en gardant son nom, puis :

```bash
python3 mix.py
```

Le WAV 48 kHz / 24 bits est recréé dans `final/` par la même commande (il n'est pas versionné, plus de 20 Mo).
