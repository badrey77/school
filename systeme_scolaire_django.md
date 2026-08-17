# Système de Gestion Scolaire — Spécifications pour Django

## 1. Présentation du projet

Application web développée avec **Django** permettant de gérer :
- Le **SIS/SGS** (Système d'Information Scolaire) : élèves, classes, enseignants, emplois du temps
- Le **module Notes/Bulletins** : saisie des notes, calcul des moyennes, génération des bulletins

---

## 2. Architecture des applications Django

Le projet sera découpé en plusieurs **apps Django**, chacune responsable d'un domaine :

```
ecole_projet/
│
├── comptes/         # Gestion des utilisateurs et authentification
├── eleves/          # Module SIS - élèves et inscriptions
├── personnel/       # Enseignants et staff administratif
├── scolarite/       # Classes, matières, emplois du temps
├── notes/           # Saisie des notes et bulletins
└── ecole_projet/    # Configuration globale du projet
```

---

## 3. App `comptes` — Authentification et rôles

Gère les utilisateurs avec différents rôles.

**Modèle principal :**
- `Utilisateur` (hérite de `AbstractUser`)
  - `role` : choix parmi `admin`, `enseignant`, `eleve`, `parent`
  - `telephone`
  - `date_creation`

**Fonctionnalités :**
- Connexion / déconnexion
- Permissions selon le rôle (via `django.contrib.auth` + `Groups`/`Permissions`)

---

## 4. App `eleves` — Module SIS/SIS

### Modèles

**`Eleve`**
| Champ | Type | Description |
|---|---|---|
| `utilisateur` | OneToOneField → Utilisateur | Compte de connexion lié |
| `matricule` | CharField (unique) | Numéro d'identification |
| `nom`, `prenom` | CharField | Identité |
| `date_naissance` | DateField | |
| `sexe` | CharField (choix) | |
| `adresse` | TextField | |
| `classe` | ForeignKey → Classe | Classe actuelle |
| `date_inscription` | DateField | |
| `statut` | CharField (choix) | `actif`, `transféré`, `diplômé`, `abandon` |

**`Parent`**
| Champ | Type | Description |
|---|---|---|
| `utilisateur` | OneToOneField → Utilisateur | |
| `eleves` | ManyToManyField → Eleve | Un parent peut avoir plusieurs enfants |
| `telephone` | CharField | |

**`Absence`**
| Champ | Type | Description |
|---|---|---|
| `eleve` | ForeignKey → Eleve | |
| `date` | DateField | |
| `justifiee` | BooleanField | |
| `motif` | TextField (optionnel) | |

---

## 5. App `personnel` — Enseignants et staff

**`Enseignant`**
| Champ | Type | Description |
|---|---|---|
| `utilisateur` | OneToOneField → Utilisateur | |
| `matricule` | CharField (unique) | |
| `matieres` | ManyToManyField → Matiere | Matières enseignées |
| `classes` | ManyToManyField → Classe | Classes assignées |

---

## 6. App `scolarite` — Structure pédagogique

**`Classe`**
| Champ | Type | Description |
|---|---|---|
| `nom` | CharField | ex: "3ème A" |
| `niveau` | CharField | ex: "Collège", "Lycée" |
| `annee_scolaire` | CharField | ex: "2025-2026" |

**`Matiere`**
| Champ | Type | Description |
|---|---|---|
| `nom` | CharField | ex: "Mathématiques" |
| `coefficient` | IntegerField | |

**`EmploiDuTemps`**
| Champ | Type | Description |
|---|---|---|
| `classe` | ForeignKey → Classe | |
| `matiere` | ForeignKey → Matiere | |
| `enseignant` | ForeignKey → Enseignant | |
| `jour` | CharField (choix) | |
| `heure_debut`, `heure_fin` | TimeField | |

---

## 7. App `notes` — Notes et bulletins

**`Evaluation`**
| Champ | Type | Description |
|---|---|---|
| `matiere` | ForeignKey → Matiere | |
| `classe` | ForeignKey → Classe | |
| `type` | CharField (choix) | `devoir`, `controle`, `examen` |
| `date` | DateField | |
| `trimestre` | CharField (choix) | `T1`, `T2`, `T3` |

**`Note`**
| Champ | Type | Description |
|---|---|---|
| `eleve` | ForeignKey → Eleve | |
| `evaluation` | ForeignKey → Evaluation | |
| `valeur` | DecimalField | Note sur 20 (ou autre échelle) |
| `date_saisie` | DateTimeField (auto) | |

**`Bulletin`** *(généré automatiquement, pas forcément stocké en DB)*
- Récupère toutes les `Note` d'un `Eleve` pour un `trimestre` donné
- Calcule la moyenne pondérée par `coefficient`
- Génère un PDF via une librairie comme **WeasyPrint** ou **ReportLab**

---

## 8. Relations entre les modèles (résumé)

```
Utilisateur (1) ─── (1) Eleve ─── (N) Note ─── (1) Evaluation ─── (1) Matiere
                        │                                              │
                        └── (N) ─── (1) Classe ─────────────────────── (1) EmploiDuTemps
                                        │
Utilisateur (1) ─── (1) Enseignant ────┘
```

---

## 9. Fonctionnalités clés à implémenter

- [ ] Authentification avec rôles (admin, enseignant, élève, parent)
- [ ] CRUD élèves, classes, matières, enseignants
- [ ] Saisie des notes par les enseignants (formulaire filtré par classe/matière)
- [ ] Calcul automatique des moyennes (générale et par matière)
- [ ] Génération de bulletins en PDF
- [ ] Tableau de bord différent selon le rôle connecté
- [ ] Suivi des absences

---

## 10. Outils et librairies Django recommandés

| Besoin | Librairie |
|---|---|
| Formulaires avancés | `django-crispy-forms` |
| Génération PDF (bulletins) | `weasyprint` ou `reportlab` |
| API (si appli mobile future) | `djangorestframework` |
| Filtres et recherche | `django-filter` |
| Administration | `django.contrib.admin` (personnalisable) |
| Export Excel (notes) | `openpyxl` |

---

## 11. Étapes de développement suggérées

1. Créer le projet Django et les apps (`comptes`, `eleves`, `personnel`, `scolarite`, `notes`)
2. Définir les modèles et faire les migrations
3. Configurer `django.contrib.admin` pour tester rapidement les données
4. Implémenter l'authentification et les permissions par rôle
5. Créer les vues et formulaires pour le SIS (élèves, classes)
6. Créer les vues de saisie des notes (accès enseignant uniquement)
7. Implémenter le calcul des moyennes et la génération des bulletins PDF
8. Ajouter les tableaux de bord (admin / enseignant / élève / parent)
9. Tests et déploiement
