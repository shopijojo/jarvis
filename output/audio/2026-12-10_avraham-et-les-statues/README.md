# Avraham et les statues (conte audio)

Conte pour enfants en hébreu, 1 min 19, produit automatiquement depuis le kit ElevenLabs (Claude Doc « Kit ElevenLabs – Avraham et les statues »).

- **Écouter :** `final/avraham-et-les-statues.mp3` (320 kbps, -16 LUFS, crête -1 dBTP)
- **Flow ElevenLabs** (toutes les prises, modifiable) : https://elevenlabs.io/app/flows/NZgJRv7pThXYq6NvZsy9
- **Coût :** environ 4 700 crédits sur 40 000 (forfait Starter)

## Voix utilisées (bibliothèque ElevenLabs, hébreu natif, modèle Eleven v3)

| Personnage | Voix | voice_id |
| --- | --- | --- |
| Narrateur | Nimrod, Warm & Confident | ZiofZHcEBTn5sRySe5h8 |
| Avraham | Dorian, Expressive Young man | PBHwEnXdzx0yfhIO2UCH |
| Terah | Erez, Natural Israeli Hebrew | AZzja2JCoYeMe9vDQBll |

Aucune voix n'a été créée par Voice Design : les voix natives de la bibliothèque évitent l'accent étranger. Terah n'a pas de voix « âgée » dans la bibliothèque hébraïque, d'où Erez (âge moyen).

## Contenu du dossier

- `stems/` : la prise retenue pour chaque réplique, bruitage et musique (`manifest.tsv` donne l'id de génération ElevenLabs de chacune)
- `mix.py` : le mixage complet (normalisation, placement, ducking, mastering)
- `final/conduite.json` : la conduite réelle, avec le temps de début de chaque élément

## Choix de mixage

- Chaque élément est normalisé seul (narrateur -20 LUFS, Avraham -19,5, Terah -18,5) puis placé à la suite avec des pauses naturelles.
- La réplique 04 est coupée dans ses deux pauses : « …מַקֵּל… » | whoosh | « וְשָׁבַר אֶת הַפְּסָלִים, » | fracas | « מִלְּבַד… ».
- Musique : MUS1 en ouverture, MUS2 (suspense) dès le fracas, retour de MUS1 pour la morale à partir de la réplique 11.
- La musique baisse automatiquement sous les voix (19 à 30 dB d'écart selon les répliques) et remonte dans les pauses. Elle est presque coupée avant le cri de Terah (07) et pendant la seconde de silence avant la réplique 10.

## Refaire le mix

Remplacer un fichier dans `stems/` en gardant son nom (par exemple une autre prise de `07_terah.mp3` téléchargée depuis le flow), puis :

```bash
python3 mix.py
```

Le WAV 48 kHz / 24 bits est recréé dans `final/` par la même commande (il n'est pas versionné, 22 Mo).
