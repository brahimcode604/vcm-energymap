# VCM EnergyMap: Energy-Efficient Video Coding for Machines

![Python 3.8](https://img.shields.io/badge/python-3.8-blue)
![Platform](https://img.shields.io/badge/platform-Linux-lightgrey)
![License](https://img.shields.io/badge/license-MIT-green)

**Reproducible energy and rate–accuracy analysis for Video Coding for Machines (VCM).** This research repository evaluates how video-compression settings affect detection accuracy, bitrate, runtime, and CPU energy in a VCM-RS v1.0 / VTM / Faster R-CNN pipeline using CompressAI-Vision.

Ce projet étudie le compromis entre précision, débit, temps d’exécution et énergie dans une chaîne de **Video Coding for Machines (VCM)**. Il mesure les différentes étapes du pipeline avec les compteurs Intel RAPL et documente les scripts, données et limites nécessaires à la reproductibilité.

**Collaboration / Contact:** [Brahim EL BAHLOUL](mailto:b.elbahloul6370@uca.ac.ma) — questions, research collaboration, dataset access, and reproducibility feedback are welcome. For contributions, see [CONTRIBUTING.md](CONTRIBUTING.md); for technical questions, [open a GitHub issue](https://github.com/brahimcode604/vcm-energymap/issues).

**Topics:** video coding for machines, video compression, energy efficiency, computer vision, object detection, reproducible research, Intel RAPL.

See [the discoverability and research-visibility checklist](docs/DISCOVERABILITY.md) for GitHub topics, release/DOI guidance, and search-engine indexing steps.

## Question de recherche et hypothèse

La question principale est : les configurations optimisant le débit sont-elles aussi celles minimisant l’énergie ? L’hypothèse est que la réduction du débit par augmentation du QP peut modifier les coûts du codec, du transfert, du décodeur et de l’inférence sans garantir la meilleure efficacité énergétique globale.

## Architecture

```text
YUV 10 bits
  -> VCM-RS v1.0 / VTM
  -> bitstream
  -> décodage PNG/YUV
  -> Faster R-CNN
  -> évaluations AP/COCO

Mesure RAPL 1 Hz : initialisation, encodage, transfert, décodage,
entrées PNG, inférence, évaluation.
```

## Contribution

Ce dépôt fournit une couche expérimentale mesurant les fenêtres temporelles et l’énergie par étape. Il ajoute les résultats agrégés, les traces légères, les scripts d’analyse, les contrôles reproductibles et les limites du protocole. VCM-RS et CompressAI-Vision restent des dépendances externes, non versionnées ici.

## Prérequis

- Linux
- Python 3.8
- CPU Intel avec accès RAPL et domaines package/core/uncore
- gcc-13 recommandé pour les composants tiers
- ffmpeg disponible
- Git
- Mesures CPU seules : aucun GPU n’est requis ni utilisé pour le protocole actuel

Les résultats ne représentent pas l’énergie complète d’un système GPU ou d’un ordinateur portable. Ils mesurent principalement le paquet CPU selon les données RAPL disponibles.

## Installation

```bash
python3.8 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Installer séparément VCM-RS v1.0 et CompressAI-Vision, puis déclarer leurs emplacements :

```bash
export VCMRS_ROOT=/chemin/vers/VCM-RS-v1.0
export COMPRESSIONAI_VISION_ROOT=/chemin/vers/CompressAI-Vision
export PROJECT_ROOT=$PWD
export DATA_ROOT=/chemin/vers/SFU-HW-Objects
```

Éviter VCM-RS v0.12. Les scripts ont besoin du `config=...` et des presets du dépôt v1.0.

## Données

Le protocole contient deux séquences : BasketballDrill 832x480 et Traffic 2560x1600, avec annotations au format COCO. Les YUV 10 bits et les PNG ne sont pas versionnés.

Préparer les données à partir du jeu SFU-HW-Objects, puis placer les fichiers hors du dépôt ou dans `DATA_ROOT`. Le pseudo-GT peut être produit avec les scripts de `scripts/data/`. Les poids Faster R-CNN ne sont pas inclus : ils doivent être téléchargés depuis leur source publique et leur empreinte conservée dans la documentation expérimentale.

## Dépendances externes

`VCM-RS-v1.0` et `CompressAI-Vision` ne sont pas des sous-dépôts versionnés ici. Voir `scripts/setup/README.md` pour les licences, emplacements et instructions d’obtention. Les versions tierces ne sont pas modifiées sans conserver un patch `.patch` dans `patches/`.

## Lancer une expérience

```bash
compressai-remote-inference --config-name eval_bd_vcmrs \
  codec=vcmrs \
  codec.encoder_config.qp=32 \
  misc.device.nn_parts=cpu \
  ++codec.device=cpu \
  dataset.settings.linear_mapper=False
```

Exemple avec le lanceur local :

```bash
python scripts/experiments/exp_run.py bd33 32 1
python scripts/experiments/exp_all.py --reps 3 --seqs bd33,tr17 --qps 22,27,32,37,42
```

Les chemins des résultats et des dépendances peuvent être configurés par les variables d’environnement documentées dans `scripts/setup/README.md`.

## Protocole énergétique

Le système doit commencer froid, avec turbo désactivé si disponible. L’échantillonnage RAPL est effectué toutes les secondes. Les mesures incluent : énergie totale, énergie nette après soustraction de la puissance au repos, durée, fréquence moyenne, température moyenne et pourcentage CPU.

- Seuil thermique actuel : 95 °C, avec trois échantillons consécutifs avant arrêt
- Refroidissement configurable avant chaque expérience
- Mesure du repos pendant 30 secondes
- Ordre aléatoire des expériences avec graine fixe
- Rep0 réservé à l’échauffement dans les analyses existantes

## Résultats

Les tableaux et figures conservés proviennent des scripts d’analyse existants :

- `results/raw/master.csv` : mesures agrégées principales
- `results/raw/baseline.csv` : détection sans pipeline de compression
- `results/raw/traces/` : séries temporelles RAPL légères
- `results/analysis/` : tables CSV et figures PNG déjà produites

Les résultats ne doivent pas être lus hors de leur protocole. Le pseudo-GT peut produire des AP optimistes ou biaisés, les répétitions disponibles peuvent être insuffisantes pour une comparaison statistique forte, et les résultats à deux contenus ne permettent pas une généralisation robuste.

## Reproduire les figures

```bash
make analyse
make analyse-all
make help
```

## Limites

- Seulement deux séquences de contenu sont analysées
- Les pseudo-GT proviennent d’une chaîne Faster R-CNN et peuvent masquer une partie du biais
- Les descripteurs ROI sont chargés avant certains postes de mesure, donc une partie de l’encodage peut être sous-estimée
- Les mesures sont limitées au paquet CPU RAPL, pas au GPU, stockage, réseau ou alimentation totale
- Le package CPU seul peut varier selon la machine, le firmware et la température
- Les presets LD/RA ne sont pas tous isolés dans toutes les variantes
- Les performances dépendent de la génération du matériel et du versionnement exact des dépendances

## Structure

```text
configs/                 configurations et variantes
scripts/setup/           installation et dépendances tierces
scripts/data/            préparation YUV/PNG et pseudo-GT
scripts/energy/          mesure RAPL et contrôle thermique
scripts/experiments/     exécution unique et balayage
scripts/analysis/        agrégation et figures
patches/                 patchs tiers enregistrés
results/raw/             master, baseline et traces légères
results/analysis/        tables CSV et figures PNG
results/figures/         figures supplémentaires
docs/                    protocole et FAQ
paper/                   article et présentation
```

## Dépannage

- Vérifier `linear_mapper=False` : une valeur par défaut peut casser les entrées 0–1.
- Utiliser `misc.device.nn_parts=cpu` et `++codec.device=cpu` pour le mode CPU documenté.
- Si ffmpeg signale `-vsync`, utiliser `-fps_mode` selon la version installée.
- Utiliser gcc-13 pour les blocs tiers connus nécessitant des corrections recentes et `-Werror`.
- Pour les erreurs `execstack` avec PyTorch 1.12 CPU, vérifier les scripts de chargement du matériel et les bibliothèques natives.
- Si RAPL est absent, arrêter les mesures énergétiques plutôt que produire des zéros silencieux.

## Licence

Le code original de ce dépôt est distribué sous licence MIT. VCM-RS, VTM, CompressAI-Vision, Detectron2, Faster R-CNN et les données tiers conservent leurs licences propres. Les poids et les données doivent être obtenus séparément.

## Citation

Voir `CITATION.cff`.
