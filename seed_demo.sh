#!/usr/bin/env bash
set -euo pipefail

python manage.py loaddata demo_referentiels
python manage.py loaddata demo_profils
python manage.py loaddata demo_utilisateurs
python manage.py loaddata demo_modules_actions
python manage.py loaddata demo_droits
python manage.py loaddata demo_geographie
python manage.py loaddata demo_patients

echo "✅ Fixtures de démo chargées."
echo "   Comptes : admin@chumea.mg / medecin@chumea.mg / infirmier@chumea.mg"
echo "   Mot de passe (à regénérer dans la fixture) : Test1234!"
