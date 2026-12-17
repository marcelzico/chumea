#!/usr/bin/env bash
# Régénère proprement toutes les migrations du projet chumea_base.
# Structure : apps à la racine (core/, patients/, diagnostics/, etc.)
# À lancer depuis la racine du projet (chumea_base/), venv activé.
set -euo pipefail

echo "==> Nettoyage des anciennes migrations..."
# Supprime __pycache__ partout
find . -type d -name "__pycache__" -prune -exec rm -rf {} + 2>/dev/null || true
# Supprime les dossiers migrations (à la racine uniquement — maxdepth 2)
find . -maxdepth 2 -type d -name "migrations" -exec rm -rf {} + 2>/dev/null || true
# Supprime la base SQLite (reset complet)
rm -f db.sqlite3

echo "==> Recréation des dossiers migrations..."
# ⚠️ ORDRE IMPORTANT : consultations AVANT parcours (parcours dépend de consultations.Visite)
# et AVANT diagnostics (DiagnosticConsultation.visite → consultations.Visite)
APPS=(
  core
  referentiels
  utilisateur
  permissions
  geographie
  patients
  antecedents
  nutrition
  obstetrique
  social
  developpement
  observations
  consultations
  parcours
  diagnostics
  actes
)

for app in "${APPS[@]}"; do
  mkdir -p "$app/migrations"
  touch "$app/migrations/__init__.py"
done

echo "==> Génération ordonnée des migrations..."
for app in "${APPS[@]}"; do
  echo "  → makemigrations $app"
  python manage.py makemigrations "$app"
done

echo "==> Application des migrations..."
python manage.py migrate

echo "==> Chargement des fixtures géographiques..."
python manage.py loaddata geographie/fixtures/demo_geographie.json || true

echo "==> Création du superutilisateur (interactif)..."
python manage.py createsuperuser || true

echo "==> Terminé."

