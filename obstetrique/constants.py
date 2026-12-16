"""
Constantes métier pour l'app obstetrique.
Listes de tuples (valeur, libellé) — pattern du socle.
"""

# ---------------------------------------------------------------------------
# Grossesse — conclusion
# ---------------------------------------------------------------------------
CONCLUSION_GROSSESSE_CHOICES = [
    ('bien_suivi_sans_pathologie', 'Grossesse bien suivie sans anamnèse pathologique'),
    ('bien_suivi_avec_pathologie', 'Grossesse bien suivie avec anamnèse pathologique'),
    ('mal_suivi_sans_pathologie', 'Grossesse mal suivie sans anamnèse pathologique'),
    ('mal_suivi_avec_pathologie', 'Grossesse mal suivie avec anamnèse pathologique'),
    ('non_suivi', 'Grossesse non suivi'),

]

# ---------------------------------------------------------------------------
# Grossesse — sérologie (JSONField)
# ---------------------------------------------------------------------------
SEROLOGIE_ITEMS = [
    ('vih', 'VIH'),
    ('vdrl', 'VDRL / Syphilis'),
    ('hbs', 'HBs (Hépatite B)'),
    ('hcv', 'HCV (Hépatite C)'),
    ('toxo', 'Toxoplasmose'),
    ('rubeole', 'Rubéole'),
]

SEROLOGIE_RESULTAT_CHOICES = [
    ('positif', 'Positif'),
    ('negatif', 'Négatif'),
    ('inconnu', 'Inconnu'),
]

# ---------------------------------------------------------------------------
# Grossesse — leucorrhée
# ---------------------------------------------------------------------------
LEUCORRHEE_COULEUR_CHOICES = [
    ('blanche', 'Blanche'),
    ('jaune', 'Jaune'),
    ('verte', 'Verte'),
    ('grise', 'Grise'),
    ('rosee', 'Rosée / sanglante'),
    ('autre', 'Autre'),
]

LEUCORRHEE_ODEUR_CHOICES = [
    ('normale', 'Normale'),
    ('fetide', 'Fétide'),
    ('aigre', 'Aigre'),
    ('autre', 'Autre'),
]

LEUCORRHEE_QUANTITE_CHOICES = [
    ('faible', 'Faible'),
    ('moyenne', 'Moyenne'),
    ('abondante', 'Abondante'),
]

# ---------------------------------------------------------------------------
# Accouchement — liquide amniotique
# ---------------------------------------------------------------------------
LIQUIDE_AMNIOTIQUE_ASPECT_CHOICES = [
    ('clair', 'Clair'),
    ('trouble', 'Trouble'),
    ('pure_pois', 'Purée de pois'),
    ('meconial', 'Méconial'),
    ('sanglant', 'Sanglant'),
    ('purulent', 'Purulent'),
]

LIQUIDE_AMNIOTIQUE_ODEUR_CHOICES = [
    ('normale', 'Normale'),
    ('fetide', 'Fétide'),
    ('autre', 'Autre'),
]

LIQUIDE_AMNIOTIQUE_QUANTITE_CHOICES = [
    ('normale', 'Normale'),
    ('oligoamnios', 'Oligoamnios'),
    ('hydramnios', 'Hydramnios'),
    ('rupture_prematuree', 'Rupture prématurée'),
]

# ---------------------------------------------------------------------------
# Accouchement
# ---------------------------------------------------------------------------
VOIE_ACCOUCHEMENT_CHOICES = [
    ('basse', 'Voie basse'),
    ('cesarienne', 'Césarienne'),
    ('instrumentale', 'Instrumentale (forceps/ventouse)'),
]

MODE_ACCOUCHEMENT_CHOICES = [
    ('spontane', 'Spontané'),
    ('dirige', 'Dirigé'),
    ('cesarienne_programmee', 'Césarienne programmée'),
    ('cesarienne_urgence', 'Césarienne en urgence'),
    ('extraction', 'Extraction instrumentale'),
]

TERME_CHOICES = [
    ('premature', 'Prématuré (< 37 SA)'),
    ('a_terme', 'À terme (37–41 SA)'),
    ('post_terme', 'Post-terme (> 41 SA)'),
]

TROPHIE_CHOICES = [
    ('hypotrophie', 'Hypotrophie'),
    ('normal', 'Normal'),
    ('macrosomie', 'Macrosomie'),
]

PRESENTATION_CHOICES = [
    ('cephale', 'Céphalique'),
    ('siege', 'Siège'),
    ('transverse', 'Transverse'),
]

