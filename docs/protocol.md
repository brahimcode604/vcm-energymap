# Protocole expérimental

## Matériel

- Linux sur CPU Intel avec RAPL
- Turbo désactivé lorsque possible
- Pas de GPU utilisé par le protocole actuel
- Enregistrement de température, fréquence, charge CPU et puissance au repos

## Conditions

- Attente de refroidissement avant chaque mesure
- Mesure de puissance au repos pendant 30 secondes
- Rep0 réservé à l’échauffement et exclu des agrégats principaux
- Arrêt thermique à 95 °C après trois échantillons consécutifs
- Ordre aléatoire avec graine fixe dans le lanceur de balayage

## Fenêtres temporelles

Chaque expérience contient des fenêtres : initialisation, encodage, transfert du bitstream, décodage, écriture/lecture PNG, inférence et évaluation. Les temps et énergies bruts/nets sont calculés à partir des horodatages RAPL et des journaux.

## Sorties

- `master.csv` : une ligne agrégée par séquence, QP et répétition
- `baseline.csv` : exécution Faster R-CNN sans codec
- `traces/` : séries RAPL autour des expériences conservées

## Interprétation

L’énergie est rapportée au paquet CPU lorsque les compteurs RAPL sont disponibles. Elle ne représente ni la consommation totale du serveur, ni celle d’un GPU ou du réseau.
