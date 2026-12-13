# Générique « Avraham et les statues » (chanson)

Chanson pour enfants en hébreu, générique du conte `../2026-12-10_avraham-et-les-statues/`.

## Consigne reçue

Une chanson en hébreu d'une minute à une minute et quart, tirée du conte : deux couplets et un refrain, Avraham avinou et l'histoire des statues, un message de emouna et de courage de dire la vérité, une mélodie moderne, entraînante et émouvante, une production de qualité adaptée aux enfants d'aujourd'hui. Paroles libres.

## Paroles

`paroles.txt` (avec voyelles, sections en anglais pour le modèle de musique). Couplet 1, refrain, couplet 2, refrain, phrase de fin.

- Couplet 1 : la boutique de Terah, « יש להם עיניים ולא רואים » (écho du Tehillim 115), Avraham brise les statues et laisse le bâton au plus grand.
- Refrain : Avraham n'a pas eu peur de dire la vérité ; « לא עץ, לא אבן » (les idoles « עץ ואבן » de la Torah) ; un seul Créateur.
- Couplet 2 : le dialogue du conte, jusqu'à « ישמעו אוזניך מה שפיך אומר ».
- Fin : « גם אני, כמו אברהם, אומר את האמת ! » (hors consigne, à retirer si besoin).

## Génération

- Outil : ElevenLabs Music v2.5, paroles fournies, 72 s, 4 variantes. Flow : https://elevenlabs.io/app/flows/jsO5xWmAiGfMwj6sjn5J
- Style : pop moderne joyeuse pour enfants vers 110 BPM, guitare acoustique, piano, claps, touche d'oud et de darbouka (rappel du conte), chanteur homme, chœur de garçons sur les refrains, dernier refrain plus émouvant.
- Coût : 2 160 crédits (540 par variante).

## Résultat de la première génération (4 variantes, `prises/`)

Écoutées une par une par Gemini (`ecoute_gemini_a.md` à `_d.md`, grille dans `question_ecoute.txt`), puis transcrites mot à mot (gemini-transcribe-1) pour d et c.

| Prise | Mélodie | Texte | Remarque |
| --- | --- | --- | --- |
| d | 4,5/5 | 3 passages déformés | La meilleure : refrain très accrocheur, chanteur homme et chœur masculin, pas d'intro instrumentale, fin un peu sèche |
| c | 3,5/5 | 2 vers déformés ou sautés | Il manque « רק השם הוא הבורא, הוא השומר » |
| b | 3,5/5 | Mots sautés, déformations | Intro et fin coupées net |
| a | 3/5 | Omissions, fin du couplet 2 coupée | Une voix féminine dans le refrain : écartée |

Transcription de la prise d : couplet 1, les deux refrains et la fin sont justes. Trois passages sont déformés :
- fin du couplet 1 : « בַּיָּד, זֶה הַכֹּל » devient une suite de syllabes sans sens ;
- couplet 2, vers 2 : « הַגָּדוֹל! וְכִי פֶּסֶל עוֹשֶׂה דָּבָר כָּזֶה » chanté approximativement (« סדבה » pour « דבר ») ;
- couplet 2, vers 4 : « רַק הַשֵּׁם הוּא הַבּוֹרֵא » mal articulé.

Ce sont les vers les plus denses (12 à 13 syllabes de mots courts) : le modèle les bouscule.
