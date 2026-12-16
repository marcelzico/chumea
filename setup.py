"""
Packaging du socle chumea_base.
Permet de l'installer en mode editable dans les projets métier :
    pip install -e /chemin/vers/chumea_base
"""
from pathlib import Path
from setuptools import setup, find_packages

BASE_DIR = Path(__file__).parent
README = (BASE_DIR / 'README.md').read_text(encoding='utf-8') if (BASE_DIR / 'README.md').exists() else ''

setup(
    name='chumea-base',
    version='1.0.0',
    description='Socle Django du projet EHR CHU Mère-Enfant Ambohomiandra (Madagascar)',
    long_description=README,
    long_description_content_type='text/markdown',
    author='Projet EHR CHUMEA',
    python_requires='>=3.10',
    packages=find_packages(include=[
        'core', 'core.*',
        'referentiels', 'referentiels.*',
        'utilisateur', 'utilisateur.*',
        'permissions', 'permissions.*',
        'geographie', 'geographie.*',
        'patients', 'patients.*',
    ], where='apps'),
    package_dir={'': 'apps'},
    include_package_data=True,
    install_requires=[
        'Django>=4.2,<5.0',
        'djangorestframework>=3.14',
        'django-filter>=23.0',
        'drf-spectacular>=0.27',
        'djangorestframework-simplejwt>=5.3',
        'Pillow>=10.0',
    ],
    classifiers=[
        'Framework :: Django',
        'Framework :: Django :: 4.2',
        'Programming Language :: Python :: 3.12',
        'Operating System :: OS Independent',
    ],
    zip_safe=False,
)
