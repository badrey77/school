from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils.translation import gettext_lazy as _


class Utilisateur(AbstractUser):
    class Role(models.TextChoices):
        ADMIN = "admin", _("Administrateur")
        ENSEIGNANT = "enseignant", _("Enseignant")
        ELEVE = "eleve", _("Élève")
        PARENT = "parent", _("Parent")

    role = models.CharField(max_length=20, choices=Role.choices, default=Role.ELEVE, verbose_name=_("rôle"))
    telephone = models.CharField(max_length=20, blank=True, verbose_name=_("téléphone"))
    date_creation = models.DateTimeField(auto_now_add=True, verbose_name=_("date de création"))

    class Meta:
        verbose_name = _("utilisateur")
        verbose_name_plural = _("utilisateurs")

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
