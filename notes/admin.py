"""
Admin pour les notes.
"""
from django.contrib import admin
from .models import Note


@admin.register(Note)
class NoteAdmin(admin.ModelAdmin):
    list_display = ('etudiant', 'matiere', 'note_cc', 'note_examen', 'moyenne')
    list_filter = ('matiere__module__filiere', 'matiere__module', 'matiere')
    search_fields = ('etudiant__matricule', 'etudiant__user__last_name')
    readonly_fields = ('moyenne',)  # calculée automatiquement

    def get_queryset(self, request):
        return super().get_queryset(request).select_related(
            'etudiant__user', 'matiere__module__filiere'
        )
