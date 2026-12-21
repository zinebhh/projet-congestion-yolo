# Plan de présentation — 15 diapositives

1. **Titre** — Détection de congestion routière par YOLOv8 et Deep SORT. Capture: tableau de bord réel.
2. **Contexte** — Comprendre les flux visuels routiers et assister une observation manuelle.
3. **Problématique** — Détecter les véhicules et résumer le trafic dans des vidéos sans confondre comptage image et véhicules uniques.
4. **Objectifs** — Détection, annotation, suivi optionnel, indicateur expérimental, export.
5. **Deep Learning et détection** — Un réseau apprend des représentations et prédit classes, boîtes et confiance.
6. **YOLOv8** — Détecteur en une étape; baseline `yolov8n.pt` préentraînée COCO. Capture: page de résultat d'image avec boîtes.
7. **Dataset et prétraitement** — Le modèle utilise COCO; aucun dataset de projet ni fine-tuning documenté. Entrée redimensionnée par Ultralytics.
8. **Pipeline** — Image/vidéo → OpenCV → YOLOv8 → filtre → Deep SORT optionnel → annotation/CSV. Capture: vidéo annotée.
9. **Deep SORT** — Association temporelle et IDs stables lorsque la dépendance est installée; discuter occultations et IDs indisponibles au fallback.
10. **Congestion** — Heuristique Fluid/Moderate/Heavy basée sur maximum d'objets/image et seuils configurables. Pas de vitesse km/h.
11. **Résultats expérimentaux** — À remplir après une vraie analyse: nom/conditions du média, FPS source, images traitées, FPS mesuré, max/frame, moyenne/frame, état. Ajouter précision/rappel uniquement après annotations de référence.
12. **Démonstration Flask** — Dashboard, upload image, upload vidéo, rendu annoté, téléchargement CSV. Captures des trois écrans réels.
13. **Limites** — COCO générique, angle/occlusions, seuils caméra, suivi facultatif, absence de calibration.
14. **Perspectives** — Dataset local annoté, calibration, validation quantitative, améliorer suivi et classes.
15. **Conclusion** — Chaîne reproductible de démonstration et indicateur exploratoire, résultats à interpréter dans leurs conditions.

## Notes orales courtes

- **YOLOv8:** « Le réseau prédit en une passe les boîtes et classes. Nous utilisons la baseline légère préentraînée COCO; elle n'a pas été fine-tunée ici. »
- **OpenCV:** « OpenCV décode les images vidéo une à une et encode une copie annotée. Le FPS de traitement est mesuré sur l'exécution. »
- **Deep SORT:** « L'association exploite la continuité entre images pour conserver des identifiants. Elle dépend de la disponibilité du paquet et peut perdre une identité en cas d'occultation. »
- **Congestion:** « Nous comparons le maximum de véhicules observés dans une image à deux seuils configurables. C'est une heuristique liée à la caméra, pas un classifieur ni une mesure universelle. »
- **Résultats:** « Je présente le fichier réellement analysé, ses conditions, le nombre de frames traitées et les valeurs du rapport; aucune performance non mesurée n'est extrapolée. »
