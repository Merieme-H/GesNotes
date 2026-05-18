from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator

class Note(models.Model):
    etudiant = models.ForeignKey('users.Etudiant', on_delete=models.CASCADE, related_name='notes')
    matiere = models.ForeignKey('academic.Matiere', on_delete=models.CASCADE, related_name='notes')
    note_cc = models.DecimalField(
        max_digits=4, decimal_places=2,
        validators=[MinValueValidator(0), MaxValueValidator(20)],
        null=True, blank=True, verbose_name="Note CC"
    )
    note_examen = models.DecimalField(
        max_digits=4, decimal_places=2,
        validators=[MinValueValidator(0), MaxValueValidator(20)],
        null=True, blank=True, verbose_name="Note Examen"
    )
    moyenne = models.DecimalField(max_digits=4, decimal_places=2, null=True, blank=True, verbose_name="Moyenne")

    class Meta:
        unique_together = ('etudiant', 'matiere')
        verbose_name = "Note"

    def calculer_moyenne(self):
        """Formule : 40% CC + 60% Examen"""
        if self.note_cc is not None and self.note_examen is not None:
            return round(float(self.note_cc) * 0.4 + float(self.note_examen) * 0.6, 2)
        return None

    def save(self, *args, **kwargs):
        self.moyenne = self.calculer_moyenne()
        super().save(*args, **kwargs)

    def prediction_reussite(self):
        if self.note_cc is None:
            return None
        cc = float(self.note_cc)
        if cc >= 14:
            return ('success', '✅ Bonne probabilité de réussite')
        elif cc >= 10:
            return ('warning', '⚠️ Résultat incertain')
        else:
            return ('danger', '❌ Risque d\'échec')

    def __str__(self):
        return f"{self.etudiant} — {self.matiere}"