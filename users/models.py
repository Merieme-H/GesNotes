from django.contrib.auth.models import AbstractUser
from django.db import models


class CustomUser(AbstractUser):
    ROLE_CHOICES = [
        ('admin', 'Administrateur'),
        ('professeur', 'Professeur'),
        ('etudiant', 'Étudiant'),
    ]
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='etudiant')

    class Meta:
        verbose_name = 'Utilisateur'
        verbose_name_plural = 'Utilisateurs'

    def save(self, *args, **kwargs):
        if self.is_superuser:
            self.role = 'admin'
        super().save(*args, **kwargs)

    def is_admin(self):
        return self.role == 'admin' or self.is_superuser

    def is_professeur(self):
        return self.role == 'professeur'

    def is_etudiant(self):
        return self.role == 'etudiant'


class Etudiant(models.Model):
    user     = models.OneToOneField(CustomUser, on_delete=models.CASCADE, related_name='etudiant_profile')
    matricule = models.CharField(max_length=20, unique=True)
    filiere  = models.ForeignKey('academic.Filiere', on_delete=models.SET_NULL, null=True, related_name='etudiants')
    groupe   = models.ForeignKey('academic.Groupe',  on_delete=models.SET_NULL, null=True, blank=True, related_name='etudiants')

    def __str__(self):
        full_name = self.user.get_full_name()
        return f"{full_name or self.user.username} ({self.matricule})"

    class Meta:
        verbose_name = 'Étudiant'
        verbose_name_plural = 'Étudiants'


class Professeur(models.Model):
    user       = models.OneToOneField(CustomUser, on_delete=models.CASCADE, related_name='professeur_profile')
    specialite = models.CharField(max_length=200)

    def __str__(self):
        full_name = self.user.get_full_name()
        return f"Prof. {full_name or self.user.username}"

    class Meta:
        verbose_name = 'Professeur'
        verbose_name_plural = 'Professeurs'
