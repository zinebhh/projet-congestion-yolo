# Méthodologie expérimentale

Le poids local `yolov8n.pt` est un modèle Ultralytics préentraîné sur COCO, pas un entraînement de ce projet. Chaque image est inférée avec un seuil de confiance configurable puis seules les classes nommées car, motorcycle, bus et truck sont conservées. Les boîtes et confiances viennent des résultats Ultralytics.

Sur vidéo, les images sont lues séquentiellement. Le CSV contient image, temps source calculé à partir du FPS vidéo, ID si attribué, classe, confiance et coordonnées en pixels. Deep SORT est activé uniquement si le paquet est disponible. Le nombre d'images contenant une détection n'est pas le nombre de véhicules uniques.

L'état de circulation compare le maximum d'objets par image avec deux seuils configurables. C'est un indicateur d'occupation apparent dépendant de la scène, sans calibration ni mesure de vitesse.
