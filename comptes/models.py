from django.contrib.auth.models import AbstractUser
from django.db import models


class Utilisateur(AbstractUser):
    class Role(models.TextChoices):
        ADMIN = "admin", "Administrateur"
        ENSEIGNANT = "enseignant", "Enseignant"
        ELEVE = "eleve", "Élève"
        PARENT = "parent", "Parent"

    role = models.CharField(max_length=20, choices=Role.choices, default=Role.ELEVE)
    telephone = models.CharField(max_length=20, blank=True)
    date_creation = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.get_full_name() or self.username} ({self.get_role_display()})"

    @property
    def is_admin_role(self):
        return self.role == self.Role.ADMIN

    @property
    def is_enseignant_role(self):
        return self.role == self.Role.ENSEIGNANT

    @property
    def is_eleve_role(self):
        return self.role == self.Role.ELEVE

    @property
    def is_parent_role(self):
        return self.role == self.Role.PARENT
