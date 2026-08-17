# Système de Gestion Scolaire

Application Django implémentant le SIS/SGS et le module Notes/Bulletins décrits
dans `systeme_scolaire_django.md`.

## Apps

- `comptes` — authentification, modèle `Utilisateur` (rôles admin/enseignant/élève/parent), tableaux de bord
- `eleves` — élèves, parents, absences (SIS)
- `personnel` — enseignants
- `scolarite` — classes, matières, emplois du temps
- `notes` — évaluations, notes, calcul de moyennes pondérées, génération de bulletins PDF

## Installation

```bash
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo   # crée des comptes de démonstration
python manage.py runserver
```

## Comptes de démonstration (`seed_demo`)

| Rôle | Identifiant | Mot de passe |
|---|---|---|
| Administrateur | `admin` | `admin1234` |
| Enseignant | `prof.martin` | `prof1234` |
| Élève | `eleve.nadia` (et 3 autres) | `eleve1234` |
| Parent | `parent.benali` | `parent1234` |

## Fonctionnalités

- Authentification avec permissions par rôle (`comptes/decorators.py`)
- CRUD élèves / classes / matières / enseignants (réservé à l'administrateur)
- Saisie des notes par les enseignants, filtrée par leurs classes/matières assignées
- Calcul automatique de la moyenne générale pondérée par coefficient (`notes/models.py::calculer_bulletin`)
- Génération de bulletins en PDF via ReportLab
- Tableaux de bord différents selon le rôle connecté
- Suivi des absences (élèves, enseignants, parents, administration)
- Interface d'administration Django (`/admin/`) pour la gestion rapide des données
