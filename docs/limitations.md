# Limites et menaces à la validité

- Deux séquences seulement : BasketballDrill et Traffic.
- Résolution, mouvement, densité d’objets et complexité du contenu restent partiellement confondus.
- Le pseudo-GT peut introduire un biais lié au modèle Faster R-CNN utilisé.
- Les descripteurs ROI peuvent être chargés avant certains postes mesurés, ce qui peut sous-estimer une part de l’encodage.
- L’infrastructure disponible ne mesure pas la consommation GPU ou totale du système.
- Les compteurs RAPL peuvent dépendre du matériel, du firmware et du micrologiciel.
- Les répétitions peuvent être insuffisantes pour confirmer toutes les différences de précision et d’énergie.
- Les variantes LD/RA et les périodes d’intra ne sont pas toutes isolées comme expériences indépendantes.
