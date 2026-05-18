"""
context_processors.py
Injecte automatiquement groupes_sidebar pour les professeurs
dans tous les templates sans avoir à le passer manuellement dans chaque vue.
"""
from users.models import Professeur
from academic.models import Groupe


def groupes_sidebar(request):
    """Passe les groupes + matières du prof à tous les templates."""
    if not request.user.is_authenticated or request.user.role != 'professeur':
        return {'groupes_sidebar': []}
    try:
        professeur = Professeur.objects.get(user=request.user)
        matieres = professeur.matieres.all().select_related('module__filiere')
        filiere_ids = set(m.module.filiere_id for m in matieres)
        groupes_sidebar = []
        for filiere_id in filiere_ids:
            groupes = Groupe.objects.filter(filiere_id=filiere_id).prefetch_related('etudiants')
            for groupe in groupes:
                mats = [m for m in matieres if m.module.filiere_id == filiere_id]
                groupes_sidebar.append({'groupe': groupe, 'matieres': mats})
        return {'groupes_sidebar': groupes_sidebar}
    except Professeur.DoesNotExist:
        return {'groupes_sidebar': []}
