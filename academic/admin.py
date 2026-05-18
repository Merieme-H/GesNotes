from django.contrib import admin
from .models import Filiere, Groupe, Module, Matiere


@admin.register(Filiere)
class FiliereAdmin(admin.ModelAdmin):
    list_display = ('nom', 'description', 'nb_groupes', 'nb_modules', 'nb_etudiants')
    search_fields = ('nom',)

    def nb_groupes(self, obj): return obj.groupes.count()
    nb_groupes.short_description = 'Groupes'

    def nb_modules(self, obj): return obj.modules.count()
    nb_modules.short_description = 'Modules'

    def nb_etudiants(self, obj): return obj.etudiants.count()
    nb_etudiants.short_description = 'Étudiants'


@admin.register(Groupe)
class GroupeAdmin(admin.ModelAdmin):
    list_display = ('nom', 'filiere', 'nb_etudiants')
    list_filter  = ('filiere',)
    search_fields = ('nom',)

    def nb_etudiants(self, obj): return obj.etudiants.count()
    nb_etudiants.short_description = 'Étudiants'


@admin.register(Module)
class ModuleAdmin(admin.ModelAdmin):
    list_display = ('nom', 'filiere', 'coefficient', 'nb_matieres')
    list_filter  = ('filiere',)
    search_fields = ('nom',)

    def nb_matieres(self, obj): return obj.matieres.count()
    nb_matieres.short_description = 'Matières'


@admin.register(Matiere)
class MatiereAdmin(admin.ModelAdmin):
    list_display     = ('nom', 'module', 'coefficient', 'get_filiere', 'nb_professeurs')
    list_filter      = ('module__filiere',)
    search_fields    = ('nom',)
    filter_horizontal = ('professeurs',)

    def get_filiere(self, obj): return obj.module.filiere.nom
    get_filiere.short_description = 'Filière'

    def nb_professeurs(self, obj): return obj.professeurs.count()
    nb_professeurs.short_description = 'Professeurs'
