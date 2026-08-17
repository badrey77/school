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
- Interface multilingue français / arabe avec bascule RTL automatique (voir ci-dessous)

## Internationalisation (français / arabe)

L'interface est disponible en français (langue par défaut) et en arabe. Le
sélecteur de langue est visible dans la barre de navigation (utilisateur
connecté ou non) et s'appuie sur le mécanisme standard de Django
(`django.middleware.locale.LocaleMiddleware` + vue `set_language`).

- Quand l'arabe est sélectionné, la page bascule automatiquement en
  `dir="rtl"` et charge la feuille de style Bootstrap RTL.
- Les bulletins PDF (ReportLab) sont également traduits : en arabe, le texte
  est mis en forme avec `arabic-reshaper` + `python-bidi` (ReportLab ne gère
  pas nativement la liaison des lettres arabes ni l'algorithme bidirectionnel)
  et rendu avec la police Amiri (`static/fonts/`, licence SIL OFL).
- Les traductions sont stockées dans `locale/ar/LC_MESSAGES/django.po`.

Après toute modification de texte traduisible, régénérer et recompiler les
messages :

```bash
python manage.py makemessages -l ar
python manage.py compilemessages
```
