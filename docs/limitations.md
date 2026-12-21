# Limites connues

- COCO et YOLOv8n constituent une baseline générique; aucun entraînement ni score local documenté n'est fourni.
- Les seuils de congestion dépendent du cadrage et ne sont pas généralisables.
- Aucun km/h n'est calculé sans calibration du plan routier et de la caméra.
- Deep SORT est optionnel. Quand absent, l'analyse et le CSV fonctionnent avec IDs vides et le compte unique est signalé indisponible.
- La sortie MP4 dépend du codec MP4V disponible dans OpenCV. Une erreur explicite est levée si l'encodeur ne s'ouvre pas.
- Les tests utilisent des images/vidéos synthétiques et un faux détecteur; ils valident le logiciel mais pas les performances de vision sur données réelles.
- Les anciennes routes caméra, carte et authentification appartiennent au prototype historique; la démonstration fiable est la nouvelle application locale `run.py`.
