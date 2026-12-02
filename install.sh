#!/bin/bash
# Installation sur Ubuntu/Debian (VPS ou espace de travail Claude). Lancer depuis la racine du dépôt.
set -e
sudo apt-get update
sudo apt-get install -y ffmpeg python3-venv python3-pip git libcairo2-dev pkg-config fonts-dejavu
# police du titre (Linux) : « Archivo Black » (facultative ; sinon une police de repli est utilisée)
python3 -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
echo "OK. Activer l'environnement : . .venv/bin/activate"
echo "Test : python pipeline.py nouveau test --musique ton_morceau.mp3 --artiste 'Artiste' --morceau 'Titre' --ambiance chill --ville miami"
