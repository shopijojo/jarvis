# Illustrations « Avraham et les statues »

Deux illustrations style livre pour enfants, cohérentes entre elles (mêmes personnages, mêmes habits, même boutique, même style).

| Fichier | Contenu |
|---|---|
| `scene1_finale.png` | Avraham seul dans la boutique de Terah, bâton en main, avant de casser les idoles |
| `scene2_finale.png` | Après la casse : Terah perplexe, Avraham lui montre le grand pesel qui tient le bâton |
| `planche_personnages.png` | Planche de référence Avraham et Terah (sert à garder les mêmes visages et habits) |
| `essais/` | Toutes les variantes écartées, en JPG réduit |

Format : 16:9, 2752 × 1536 px (2K), PNG.

## Outil et coût

- Higgsfield, modèle Nano Banana Pro (le même modèle que gemini-3-pro-image chez ElevenLabs).
- 44 crédits Higgsfield au total (solde 842 → 798) : planche 8, scène 1 trois essais 24, retouche 4, scène 2 8.
- Même travail chez ElevenLabs : environ 4 900 crédits par lot de 4 images, d'où le choix de Higgsfield pour les images.
- Le serveur d'images de Higgsfield (`d8j0ntlcm91z4.cloudfront.net`) a été ajouté aux hôtes autorisés de l'environnement pour pouvoir télécharger les images.

## Méthode (pour refaire d'autres scènes)

1. **Planche de personnages** générée en premier (4 variantes, choix de la A).
2. **Scène 1** générée avec la planche en image de référence.
3. **Scène 2** générée avec deux références : la planche (personnages) et la scène 1 finale (décor, idoles, lumière).

Pour une scène 3, réutiliser les mêmes références (job ids Higgsfield) :
- planche A : `d2e60121-e9ed-41e0-9875-6176d0a400ca`
- scène 1 finale : `f242d2bd-0d1c-4171-9a63-a5c3fac0b3f7`
- scène 2 finale : `968165ad-bb7e-476f-8ae5-6afaaaf9ed23`

## Personnages (description de référence)

- **Avraham** : jeune homme d'environ 20 ans, barbe courte brun foncé, visage calme et bienveillant. Robe longue en lin crème, ceinture tissée bleu indigo, coiffe couleur sable avec bandeau bleu, sandales en cuir.
- **Terah** : homme d'une soixantaine d'années, longue barbe gris-blanc, sourcils broussailleux. Robe longue rouge terre cuite à bordure ocre dorée, surveste brune sans manches, bonnet rond en feutre brun foncé, ceinture en cuir avec bourse, sandales.

## Choix sur les idoles

- Essai 1 : idoles trop variées, grand pesel torse nu. Écarté.
- Essai 2 : idoles en vieillards barbus avec petite calotte, trop proches de l'image d'un Juif pieux. Écarté.
- Essai 3 (retenu) : style sumérien, crâne lisse, grands yeux fixes, mains jointes, corps en cône d'argile, sans barbe ni coiffe. Clairement des objets un peu ridicules, pas des personnes.
- Retouche ciblée de la scène 1 : le grand pesel reçoit une robe d'argile jusqu'au cou.

## Prompts

### Planche
A character reference sheet for a Jewish children's picture book, painted in a warm, soft gouache and watercolor style [...] Avraham (young man of about twenty, short neat dark-brown beard, cream linen robe, indigo-blue sash, sand-colored head covering, sandals) and Terah (man in his sixties, long grey-white beard, terracotta-red merchant's robe with golden-ochre border, brown sleeveless overcoat, rounded dark-brown felt cap, leather belt with coin pouch). Both modestly dressed and fully covered. Small head-and-shoulders close-up above each figure. No text.

### Scène 1 (essai 3)
Référence : planche A. Idol shop in Ur Kasdim, late afternoon, golden light from a doorway on the left. Idols in the ancient Sumerian style: smooth round bald head, no hair, no beard, no hat, huge round staring eyes, tiny straight mouth, hands clasped at the chest, cone-shaped clay body. One very large idol on a platform on the right, arms forward, hands open. Avraham alone in the middle, wooden staff upright in his right hand, calm, confident, quietly determined. Nothing broken yet.

Retouche : only the large idol changes, its clay body covers it fully from the neck down like a plain long robe, no chest details, everything else unchanged.

### Scène 2
Références : planche A + scène 1 finale. Same shop a little later. Small idols broken on floor and shelves like broken pottery, a little comic, not violent. The large idol stands whole with the staff placed in its hands. Terah near the doorway, one hand stroking his beard, the other held out toward the big idol, perplexed, beginning to realize what he said makes no sense, not angry. Avraham in the middle, empty-handed, gently gesturing toward the big idol, calm, kind, gently firm, respectful toward his father.
