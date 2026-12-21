# Plateforme d'analyse de congestion routière — YOLOv8 et Deep SORT

## Aperçu et problématique

Ce projet académique étudie la détection de véhicules dans des images et vidéos de circulation. L'objectif est d'observer automatiquement les voitures, motos, bus et camions, de visualiser les détections et de produire des statistiques reproductibles. Une forte variation de trafic est difficile à résumer manuellement; la plateforme fournit un outil de démonstration et d'analyse exploratoire.

## Objectifs et technologies

- Détection des véhicules avec Ultralytics YOLOv8 et le modèle préentraîné COCO `yolov8n.pt` (aucun entraînement personnalisé n'est revendiqué).
- Lecture et annotation par OpenCV; interface web Flask.
- Association temporelle Deep SORT facultative si `deep-sort-realtime` est installé.
- Exports CSV et historique SQLite local.

YOLOv8 est un détecteur en une étape: l'image est traitée par un réseau convolutif qui prédit les boîtes, les classes et les confiances. Le service partagé charge ses poids une seule fois par processus et filtre par les noms de classes COCO (`car`, `motorcycle`, `bus`, `truck`).

## Chaîne de traitement

Image/vidéo téléchargée → validation → décodage OpenCV → inférence YOLOv8 → filtre des véhicules → annotations → résultats et export CSV. Pour les vidéos, Deep SORT peut associer les boîtes entre images et attribuer des IDs; les détections de chaque image et le nombre d'IDs uniques sont des mesures différentes.

## Congestion et interprétation

L'état Fluid/Moderate/Heavy est une heuristique expérimentale fondée sur le maximum de véhicules détectés dans une image. Les seuils par défaut sont 8 et 16 et sont configurables (`CONGESTION_MODERATE`, `CONGESTION_HEAVY`). Ils doivent être ajustés à l'angle, au champ de vision, à la résolution et à la route. Ce n'est ni une vérité scientifique universelle ni un classifieur entraîné. Aucune vitesse réelle n'est calculée; sans calibration, un déplacement en pixels ne peut pas être converti en km/h.

## Installation (PowerShell)

Python 3.10–3.13 est recommandé pour la compatibilité des paquets vision. Dans le dossier du projet:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Copier `.env.example` vers `.env` et adapter au besoin. Les variables peuvent aussi être définies dans PowerShell. Les poids `yolov8n.pt` présents dans ce dépôt sont utilisés localement. Si absents, Ultralytics peut télécharger les poids officiels lors de la première inférence, avec réseau.

## Lancement

```powershell
$env:FLASK_SECRET_KEY = [guid]::NewGuid().ToString('N')
python run.py
```

Ouvrir [http://127.0.0.1:5000/dashboard](http://127.0.0.1:5000/dashboard), [http://127.0.0.1:5000/analyse-image](http://127.0.0.1:5000/analyse-image) ou [http://127.0.0.1:5000/analyse-video](http://127.0.0.1:5000/analyse-video). Le serveur local est destiné à la démonstration, pas à une exposition publique.

## Utilisation

1. Ouvrir Analyse image, choisir JPG/PNG/BMP/WebP puis lancer l'analyse. La page affiche l'image annotée, chaque classe, confiance et boîte, et le compte total.
2. Ouvrir Analyse vidéo, choisir MP4/MOV/AVI/MKV/WebM puis attendre la fin du traitement. La page propose la vidéo annotée et un CSV par détection, avec image source, cadence de traitement et estimation de congestion.
3. Le tableau de bord affiche les analyses réellement sauvegardées et propose leurs résultats, CSV vidéo et rapport PDF local. Aucune donnée de démonstration fictive n'est injectée.

La cadence affichée est le nombre d'images traitées par seconde mesuré pendant cette analyse; elle ne garantit pas le temps réel. Les dimensions/FPS source sont distincts de la vitesse de traitement.

## Limites et perspectives

Le poids COCO est généraliste et n'a pas été entraîné spécifiquement sur les routes locales. Les occultations, vues aériennes, nuit, pluie et petits objets peuvent réduire la qualité. Deep SORT est facultatif; quand absent, les IDs uniques sont indiqués indisponibles. Les seuils de congestion sont des paramètres d'expérience. Pas de calibration caméra, géométrie de voie, données terrain ni métriques de validation fournies. Les perspectives sont une annotation locale, une calibration, une validation sur vidéos représentatives et une évaluation documentée de précision/rappel et suivi.

## Vérification

Lancer `python -m unittest discover -s tests -v` pour les tests unitaires. Ils couvrent les routes, la validation, le filtre, le parseur heuristique, les vidéos synthétiques et le CSV; ils ne constituent pas une validation de performance du modèle sur un jeu réel.
