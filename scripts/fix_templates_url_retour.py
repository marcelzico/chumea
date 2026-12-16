"""
Remplace dans tous les templates :
- {% url url_retour %} → {{ url_retour }}
- {% url url_retour utilisateur.pk %} → {{ url_retour }}  (variante avec arg)
"""
import re
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent / 'chumea_base' / 'templates'

# Toutes les variantes de {% url url_retour ... %}
PATTERN = re.compile(r'\{%\s*url\s+url_retour(\s+[^%]*)?\s*%\}')

total = 0
for tpl in BASE.rglob('*.html'):
    texte = tpl.read_text(encoding='utf-8')
    nouveau, n = PATTERN.subn('{{ url_retour }}', texte)
    if n > 0:
        tpl.write_text(nouveau, encoding='utf-8')
        print(f'✓ {tpl.relative_to(BASE.parent)} — {n} occurrence(s)')
        total += n

print(f'\nTotal : {total} occurrence(s) corrigées.')
