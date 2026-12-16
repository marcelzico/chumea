#!/usr/bin/env bash
# Régénère proprement toutes les migrations du socle chumea_base.
# À lancer depuis la racine du projet, venv activé.
set -euo pipefail

echo "==> Nettoyage des anciennes migrations..."
find apps -type d -name "__pycache__" -prune -exec rm -rf {} + 2>/dev/null || true
find apps -type d -name "migrations" -exec rm -rf {} + 2>/dev/null || true
rm -f db.sqlite3

echo "==> Recréation des dossiers migrations..."
for app in core referentiels utilisateur permissions geographie patients; do
  mkdir -p "apps/$app/migrations"
  touch "apps/$app/migrations/__init__.py"
done

echo "==> Génération ordonnée des migrations..."
python manage.py makemigrations core
python manage.py makemigrations referentiels
python manage.py makemigrations utilisateur
python manage.py makemigrations permissions
python manage.py makemigrations geographie
python manage.py makemigrations patients

echo "==> Application des migrations..."
python manage.py migrate

echo "==> Chargement des fixtures géographiques..."
python manage.py loaddata apps/geographie/fixtures/demo_geographie.json || true

echo "==> Création du superutilisateur (interactif)..."
python manage.py createsuperuser || true

echo "==> Terminé."

