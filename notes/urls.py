from django.urls import path
from . import views

urlpatterns = [
    # Auth
    path('login/',   views.login_view,  name='login'),
    path('logout/',  views.logout_view, name='logout'),
    path('',         views.dashboard,   name='dashboard'),

    # Étudiant
    path('etudiant/',            views.etudiant_dashboard, name='etudiant_dashboard'),
    path('etudiant/profil/',     views.profil_etudiant,    name='profil_etudiant'),
    path('etudiant/simulation/', views.simulation_moyenne, name='simulation_moyenne'),

    # Professeur
    path('professeur/',                                         views.professeur_dashboard,  name='professeur_dashboard'),
    path('professeur/profil/',                                  views.profil_professeur,     name='profil_professeur'),
    path('professeur/groupe/<int:groupe_id>/matiere/<int:matiere_id>/', views.saisir_notes_groupe, name='saisir_notes_groupe'),
    path('professeur/matiere/<int:matiere_id>/export/',         views.export_notes_csv,      name='export_notes_csv'),

    # Classements
    path('classement/module/<int:module_id>/',   views.classement_module, name='classement_module'),
    path('classement/groupe/<int:groupe_id>/',   views.classement_groupe, name='classement_groupe'),
    path('classement/global/', views.classement_tous_etudiants, name='classement_global'),

    # Admin
    path('admin-dashboard/', views.admin_dashboard, name='admin_dashboard'),
]
