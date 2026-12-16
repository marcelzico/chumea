"""
Constantes métier pour l'app developpement.
"""

CONCLUSION_DPM_CHOICES = [
    ('normal', 'Développement normal'),
    ('retard_leger', 'Retard léger'),
    ('retard_modere', 'Retard modéré'),
    ('retard_severe', 'Retard sévère'),
    ('retard_global', 'Retard global'),
    ('regression', 'Régression'),
    ('non_evalue', 'Non évalué'),
]

# Tranches d'âge communes aux 4 sous-domaines DPM
TRANCHES_AGE_DPM = [
    ('naissance_3_mois', 'Naissance - 3 mois'),
    ('3_6_mois', '3 - 6 mois'),
    ('6_12_mois', '6 - 12 mois'),
    ('12_18_mois', '12 - 18 mois'),
    ('18_24_mois', '18 - 24 mois'),
    ('24_36_mois', '24 - 36 mois'),
]

# Domaines DPM (clés utilisées dans le JSON grille + noms des modèles enfants)
DOMAINES_DPM = [
    ('langage', 'Langage'),
    ('motricite', 'Motricité'),
    ('prehension', 'Préhension'),
    ('relationnel', 'Relationnel'),
]

# Tanner — stades 1 à 5
TANNER_STADE_CHOICES = [
    ('1', 'Stade 1'),
    ('2', 'Stade 2'),
    ('3', 'Stade 3'),
    ('4', 'Stade 4'),
    ('5', 'Stade 5'),
]

# Grille Tanner Garçon — critères cochables par stade
GRILLE_TANNER_GARCON = {
    "poils_pubiens": {
        "1": [{"code": "aucun_poil", "label": "Aucun poil pubien"}],
        "2": [
            {"code": "poils_long_clairs", "label": "Poils longs, clairs, légèrement pigmentés"},
            {"code": "base_penis", "label": "Localisés à la base du pénis"},
        ],
        "3": [
            {"code": "poils_fonces", "label": "Poils plus foncés, plus épais"},
            {"code": "pubis", "label": "S'étendent sur le pubis"},
        ],
        "4": [
            {"code": "poils_type_adulte", "label": "Poils de type adulte"},
            {"code": "pas_cuisse", "label": "N'atteignent pas les cuisses"},
        ],
        "5": [
            {"code": "extension_cuisses", "label": "Extension vers les cuisses"},
            {"code": "ligne_ombilicale", "label": "Extension vers la ligne ombilicale"},
        ],
    },
    "genital": {
        "1": [
            {"code": "testicules_petits", "label": "Testicules petits, prépubères"},
            {"code": "scrotum_fin", "label": "Scrotum fin"},
        ],
        "2": [
            {"code": "augmentation_testicules", "label": "Augmentation du volume testiculaire (> 4 ml)"},
            {"code": "scrotum_rouge", "label": "Scrotum rougi, plus fin"},
        ],
        "3": [
            {"code": "penis_allonge", "label": "Allongement du pénis"},
            {"code": "testicules_8_10", "label": "Testicules 8-10 ml"},
        ],
        "4": [
            {"code": "penis_large", "label": "Pénis large"},
            {"code": "gland_develop", "label": "Développement du gland"},
            {"code": "testicules_12_15", "label": "Testicules 12-15 ml"},
        ],
        "5": [
            {"code": "adulte", "label": "Organes génitaux de type adulte"},
            {"code": "testicules_15_25", "label": "Testicules 15-25 ml"},
        ],
    },
}

# Grille Tanner Fille — critères cochables par stade
GRILLE_TANNER_FILLE = {
    "poils_pubiens": {
        "1": [{"code": "aucun_poil", "label": "Aucun poil pubien"}],
        "2": [
            {"code": "poils_long_clairs", "label": "Poils longs, clairs, légèrement pigmentés"},
            {"code": "levres_grandes", "label": "Le long des grandes lèvres"},
        ],
        "3": [
            {"code": "poils_fonces", "label": "Poils plus foncés, plus épais"},
            {"code": "pubis", "label": "S'étendent sur le pubis"},
        ],
        "4": [
            {"code": "poils_type_adulte", "label": "Poils de type adulte"},
            {"code": "pas_cuisse", "label": "N'atteignent pas les cuisses"},
        ],
        "5": [
            {"code": "extension_cuisses", "label": "Extension vers les cuisses"},
            {"code": "ligne_ombilicale", "label": "Extension vers la ligne ombilicale"},
        ],
    },
    "seins": {
        "1": [
            {"code": "pas_developpement", "label": "Pas de développement mammaire"},
        ],
        "2": [
            {"code": "bourgeon", "label": "Bourgeon mammaire"},
            {"code": "areole_elargie", "label": "aréole élargie"},
        ],
        "3": [
            {"code": "seins_petits", "label": "Seins et aréoles plus larges, sans séparation"},
        ],
        "4": [
            {"code": "areole_saillante", "label": "Aréole et papille saillantes"},
            {"code": "double_contour", "label": "Double contour"},
        ],
        "5": [
            {"code": "seins_adulte", "label": "Seins de type adulte"},
            {"code": "papille_saillante", "label": "Papille saillante"},
        ],
    },
}

# Choix du statut ménarche
MENARCHE_CHOICES = [
    ('non', 'Non'),
    ('oui', 'Oui'),
    ('inconnu', 'Inconnu'),
]

