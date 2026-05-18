from django.db import models


class Filiere(models.Model):
    nom = models.CharField(max_length=200, unique=True, verbose_name="Nom")
    description = models.TextField(blank=True, verbose_name="Description")

    def __str__(self):
        return self.nom

    class Meta:
        verbose_name = "Filière"


class Groupe(models.Model):
    """
    Groupe TD/TP au sein d'une filière.
    Ex : IIR-G1, IIR-G2, GC-G1
    """
    nom = models.CharField(max_length=50, verbose_name="Nom du groupe")
    filiere = models.ForeignKey(Filiere, on_delete=models.CASCADE, related_name='groupes')

    def __str__(self):
        return f"{self.nom} ({self.filiere.nom})"

    class Meta:
        verbose_name = "Groupe"
        unique_together = ('nom', 'filiere')


class Module(models.Model):
    nom = models.CharField(max_length=200, verbose_name="Nom")
    coefficient = models.PositiveIntegerField(default=1, verbose_name="Coefficient")
    filiere = models.ForeignKey(Filiere, on_delete=models.CASCADE, related_name='modules')

    def __str__(self):
        return f"{self.nom} ({self.filiere.nom})"

    class Meta:
        verbose_name = "Module"


class Matiere(models.Model):
    nom = models.CharField(max_length=200, verbose_name="Nom")
    coefficient = models.PositiveIntegerField(default=1, verbose_name="Coefficient")
    module = models.ForeignKey(Module, on_delete=models.CASCADE, related_name='matieres')
    professeurs = models.ManyToManyField('users.Professeur', related_name='matieres', blank=True)

    def __str__(self):
        return f"{self.nom} — {self.module.nom}"

    class Meta:
        verbose_name = "Matière"
