# Protocole de prise de vue

Objectif : des vidéos homogènes, pour que les mesures soient comparables d'un swing à l'autre.

## Réglages
- **Ralenti 240 fps** (indispensable pour séquence et lag : la descente dure ~0,25 s ≈ 60 images à 240 fps, ≈ 8 à 30 fps).
- Résolution 1080p minimum. Lumière de face ou latérale, jamais en contre-jour.
- Téléphone sur **trépied**, immobile, **à hauteur de hanche**, horizontal ou vertical mais constant.
- Cadre : **corps entier + club au top + balle**, avec de la marge au-dessus de la tête.
- Un swing par vidéo, démarrer 1 s avant l'adresse, arrêter 2 s après le finish.

## Vue de face (face-on, FO)
- Caméra perpendiculaire à la ligne de jeu, face au joueur, centrée sur la poitrine / la balle.
- Distance ≈ 3 m.

## Vue dans l'axe (down-the-line, DTL)
- Caméra **derrière le joueur, sur la ligne mains → cible** (c'est ce qui définit la ligne de jeu pour le critère `alignment`).
- Distance ≈ 3 m, objectif pointé vers la cible.

## Tenue
- Vêtements près du corps de préférence, couleur contrastée avec le fond.

## Rangement
Noms de fichiers libres (ceux du téléphone conviennent). Seule contrainte : déposer chaque vidéo dans
`raw/<face_on|dtl>/<driver|wood|iron>/` (cf. `DATA.md`).
Pour associer les deux vues d'un même swing, lancer les deux enregistrements à quelques secondes
d'intervalle (idéalement deux téléphones simultanément).
