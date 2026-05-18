"""
populate_db.py — Données de test GesNotes avec groupes TD/TP
"""
import os, django
from decimal import Decimal
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.settings')
django.setup()

from django.contrib.auth import get_user_model
from users.models import Etudiant, Professeur
from academic.models import Filiere, Groupe, Module, Matiere
from notes.models import Note

User = get_user_model()
print("\n🚀 Génération des données GesNotes\n")

# Superuser → admin
for su in User.objects.filter(is_superuser=True):
    if su.role != 'admin': su.role = 'admin'; su.save(); print(f"✅ {su.username} → admin")

# ── Filières ──────────────────────────────────────────
fil_iir, _ = Filiere.objects.get_or_create(nom="Ingénierie Informatique & Réseaux", defaults={'description': "Cycle ingénieur IIR S6"})
fil_gc,  _ = Filiere.objects.get_or_create(nom="Génie Civil, Bâtiments & Travaux Publics", defaults={'description': "Cycle ingénieur GC S6"})
print(f"✔ Filières : {fil_iir.nom} | {fil_gc.nom}")

# ── Groupes ───────────────────────────────────────────
grp_iir1, _ = Groupe.objects.get_or_create(nom="IIR-G1", defaults={'filiere': fil_iir})
grp_iir2, _ = Groupe.objects.get_or_create(nom="IIR-G2", defaults={'filiere': fil_iir})
grp_gc1,  _ = Groupe.objects.get_or_create(nom="GC-G1",  defaults={'filiere': fil_gc})
grp_gc2,  _ = Groupe.objects.get_or_create(nom="GC-G2",  defaults={'filiere': fil_gc})
print(f"✔ Groupes : IIR-G1, IIR-G2, GC-G1, GC-G2")

# ── Modules IIR ───────────────────────────────────────
mod_dev,  _ = Module.objects.get_or_create(nom="Développement & POO",      defaults={'coefficient': 3, 'filiere': fil_iir})
mod_res,  _ = Module.objects.get_or_create(nom="Réseaux & Systèmes",        defaults={'coefficient': 3, 'filiere': fil_iir})
mod_data, _ = Module.objects.get_or_create(nom="Données & Méthodes",        defaults={'coefficient': 2, 'filiere': fil_iir})
mod_gen,  _ = Module.objects.get_or_create(nom="Culture Générale & Projet", defaults={'coefficient': 2, 'filiere': fil_iir})

# ── Modules GC ────────────────────────────────────────
mod_struct,  _ = Module.objects.get_or_create(nom="Structure & Mécanique",     defaults={'coefficient': 3, 'filiere': fil_gc})
mod_hydraul, _ = Module.objects.get_or_create(nom="Hydraulique & Topographie", defaults={'coefficient': 3, 'filiere': fil_gc})
mod_gestion, _ = Module.objects.get_or_create(nom="Gestion & Droit",           defaults={'coefficient': 2, 'filiere': fil_gc})
mod_methgc,  _ = Module.objects.get_or_create(nom="Méthodes & Optimisation",   defaults={'coefficient': 2, 'filiere': fil_gc})
print("✔ Modules créés")

# ── Professeurs ───────────────────────────────────────
profs_data = [
    ('prof_benali',    'Karim',   'Benali',    'k.benali@emsi.ma',    'Programmation & Génie Logiciel'),
    ('prof_elkarimi',  'Nadia',   'El Karimi', 'n.elkarimi@emsi.ma',  'Réseaux & Télécommunications'),
    ('prof_fassi',     'Youssef', 'Fassi',     'y.fassi@emsi.ma',     'Bases de données & Analyse'),
    ('prof_alaoui',    'Samira',  'Alaoui',    's.alaoui@emsi.ma',    'Langues & Communication'),
    ('prof_tahiri',    'Hassan',  'Tahiri',    'h.tahiri@emsi.ma',    'Structure & Mécanique'),
    ('prof_benkirane', 'Fatima',  'Benkirane', 'f.benkirane@emsi.ma', 'Hydraulique & Topographie'),
    ('prof_chraibi',   'Mehdi',   'Chraibi',   'm.chraibi@emsi.ma',   'Gestion & Droit'),
]
prof_obj = {}
for username, first, last, email, specialite in profs_data:
    user, created = User.objects.get_or_create(username=username, defaults={'first_name': first, 'last_name': last, 'email': email, 'role': 'professeur'})
    if created: user.set_password('prof1234'); user.save()
    prof, _ = Professeur.objects.get_or_create(user=user, defaults={'specialite': specialite})
    prof_obj[username] = prof
print("✔ Professeurs créés")

# ── Matières IIR ──────────────────────────────────────
matieres_iir = [
    ("Programmation Orientée Objet 2",     2, mod_dev,  'prof_benali'),
    ("TP POO",                             1, mod_dev,  'prof_benali'),
    ("Conception Orientée Objet",          2, mod_dev,  'prof_benali'),
    ("TCP/IP & Couches Applicatives",      2, mod_res,  'prof_elkarimi'),
    ("Réseaux Locaux & Interconnexion",    2, mod_res,  'prof_elkarimi'),
    ("Système d'Exploitation 4 (UNIX)",    2, mod_res,  'prof_elkarimi'),
    ("SQL Server",                         2, mod_data, 'prof_fassi'),
    ("Analyse de Données",                 2, mod_data, 'prof_fassi'),
    ("Programmation Linéaire",             2, mod_data, 'prof_fassi'),
    ("Anglais 6",                          1, mod_gen,  'prof_alaoui'),
    ("Analyse Financière",                 1, mod_gen,  'prof_alaoui'),
    ("Droit des Affaires",                 1, mod_gen,  'prof_alaoui'),
    ("Initiation à la Recherche",          1, mod_gen,  'prof_alaoui'),
    ("PFA",                                2, mod_gen,  'prof_benali'),
]
mat_iir = {}
for nom, coef, module, pk in matieres_iir:
    mat, _ = Matiere.objects.get_or_create(nom=nom, module=module, defaults={'coefficient': coef})
    mat.professeurs.add(prof_obj[pk]); mat_iir[nom] = mat

# ── Matières GC ───────────────────────────────────────
matieres_gc = [
    ("Résistance des Matériaux II",        2, mod_struct,  'prof_tahiri'),
    ("TP RDM II",                          1, mod_struct,  'prof_tahiri'),
    ("Méthode des Éléments Finis",         2, mod_struct,  'prof_tahiri'),
    ("TP Méthode des Éléments Finis",      1, mod_struct,  'prof_tahiri'),
    ("Hydraulique Appliquée",              2, mod_hydraul, 'prof_benkirane'),
    ("Topographie",                        2, mod_hydraul, 'prof_benkirane'),
    ("Gestion des Entreprises",            2, mod_gestion, 'prof_chraibi'),
    ("Comptabilité Analytique",            2, mod_gestion, 'prof_chraibi'),
    ("Droit des Contrats",                 1, mod_gestion, 'prof_chraibi'),
    ("Anglais 6",                          1, mod_methgc,  'prof_alaoui'),
    ("Procédés Généraux de Construction",  2, mod_methgc,  'prof_tahiri'),
    ("Recherche Opérationnelle",           2, mod_methgc,  'prof_fassi'),
    ("TEC 4",                              1, mod_methgc,  'prof_alaoui'),
]
mat_gc = {}
for nom, coef, module, pk in matieres_gc:
    mat, _ = Matiere.objects.get_or_create(nom=nom, module=module, defaults={'coefficient': coef})
    mat.professeurs.add(prof_obj[pk]); mat_gc[nom] = mat
print("✔ Matières créées")

# ── Étudiants (avec groupes) ──────────────────────────
# (username, prénom, nom, email, matricule, filière, groupe)
etudiants_data = [
    # IIR-G1 (bons résultats)
    ('etu_aarab',     'Imane',    'Aarab',      'i.aarab@emsi-student.ma',     'IIR2026001', fil_iir, grp_iir1),
    ('etu_bensouda',  'Othmane',  'Bensouda',   'o.bensouda@emsi-student.ma',  'IIR2026002', fil_iir, grp_iir1),
    ('etu_cherkaoui', 'Zineb',    'Cherkaoui',  'z.cherkaoui@emsi-student.ma', 'IIR2026003', fil_iir, grp_iir1),
    # IIR-G2 (résultats mixtes)
    ('etu_drissi',    'Hamza',    'Drissi',     'h.drissi@emsi-student.ma',    'IIR2026004', fil_iir, grp_iir2),
    ('etu_elhanchi',  'Salma',    'El Hanchi',  's.elhanchi@emsi-student.ma',  'IIR2026005', fil_iir, grp_iir2),
    ('etu_filali',    'Anas',     'Filali',     'a.filali@emsi-student.ma',    'IIR2026006', fil_iir, grp_iir2),
    # GC-G1 (bons résultats)
    ('etu_ghazali',   'Hajar',    'Ghazali',    'h.ghazali@emsi-student.ma',   'GC2026001',  fil_gc,  grp_gc1),
    ('etu_hassani',   'Yassine',  'Hassani',    'y.hassani@emsi-student.ma',   'GC2026002',  fil_gc,  grp_gc1),
    ('etu_idrissi',   'Nour',     'Idrissi',    'n.idrissi@emsi-student.ma',   'GC2026003',  fil_gc,  grp_gc1),
    # GC-G2 (résultats mixtes)
    ('etu_jamai',     'Khalid',   'Jamai',      'k.jamai@emsi-student.ma',     'GC2026004',  fil_gc,  grp_gc2),
    ('etu_kettani',   'Rania',    'Kettani',    'r.kettani@emsi-student.ma',   'GC2026005',  fil_gc,  grp_gc2),
    ('etu_lahrizi',   'Soufiane', 'Lahrizi',    's.lahrizi@emsi-student.ma',   'GC2026006',  fil_gc,  grp_gc2),
]
etu_obj = {}
for username, first, last, email, matricule, filiere, groupe in etudiants_data:
    user, created = User.objects.get_or_create(username=username, defaults={'first_name': first, 'last_name': last, 'email': email, 'role': 'etudiant'})
    if created: user.set_password('etu1234'); user.save()
    etu, _ = Etudiant.objects.get_or_create(user=user, defaults={'matricule': matricule, 'filiere': filiere, 'groupe': groupe})
    if not created and etu.groupe != groupe: etu.groupe = groupe; etu.save()
    etu_obj[username] = etu
print("✔ Étudiants créés avec groupes")

# ── Notes ─────────────────────────────────────────────
all_notes = [
    # Imane Aarab IIR-G1 ~16
    ('etu_aarab','Programmation Orientée Objet 2',16.0,17.0),('etu_aarab','TP POO',17.0,18.0),
    ('etu_aarab','Conception Orientée Objet',15.5,16.5),('etu_aarab',"TCP/IP & Couches Applicatives",14.0,15.0),
    ('etu_aarab','Réseaux Locaux & Interconnexion',15.0,16.0),('etu_aarab',"Système d'Exploitation 4 (UNIX)",14.5,15.5),
    ('etu_aarab','SQL Server',16.0,17.0),('etu_aarab','Analyse de Données',15.0,16.0),
    ('etu_aarab','Programmation Linéaire',14.0,15.0),('etu_aarab','Anglais 6',16.0,15.0),
    ('etu_aarab','Analyse Financière',13.0,14.0),('etu_aarab','Droit des Affaires',14.0,15.0),
    ('etu_aarab',"Initiation à la Recherche",16.0,17.0),('etu_aarab','PFA',17.0,17.0),
    # Othmane Bensouda IIR-G1 ~13
    ('etu_bensouda','Programmation Orientée Objet 2',13.0,14.0),('etu_bensouda','TP POO',14.0,13.0),
    ('etu_bensouda','Conception Orientée Objet',12.5,13.5),('etu_bensouda',"TCP/IP & Couches Applicatives",13.0,14.0),
    ('etu_bensouda','Réseaux Locaux & Interconnexion',12.0,13.0),('etu_bensouda',"Système d'Exploitation 4 (UNIX)",11.5,12.5),
    ('etu_bensouda','SQL Server',13.5,14.0),('etu_bensouda','Analyse de Données',12.0,13.0),
    ('etu_bensouda','Programmation Linéaire',11.0,12.0),('etu_bensouda','Anglais 6',14.0,13.0),
    ('etu_bensouda','Analyse Financière',12.0,11.0),('etu_bensouda','Droit des Affaires',13.0,12.0),
    ('etu_bensouda',"Initiation à la Recherche",12.5,13.5),('etu_bensouda','PFA',14.0,14.0),
    # Zineb Cherkaoui IIR-G1 ~11
    ('etu_cherkaoui','Programmation Orientée Objet 2',11.0,12.0),('etu_cherkaoui','TP POO',10.5,11.5),
    ('etu_cherkaoui','Conception Orientée Objet',10.0,11.0),('etu_cherkaoui',"TCP/IP & Couches Applicatives",11.5,12.0),
    ('etu_cherkaoui','Réseaux Locaux & Interconnexion',10.0,11.0),('etu_cherkaoui',"Système d'Exploitation 4 (UNIX)",11.0,10.5),
    ('etu_cherkaoui','SQL Server',12.0,11.5),('etu_cherkaoui','Analyse de Données',10.5,11.0),
    ('etu_cherkaoui','Programmation Linéaire',10.0,10.5),('etu_cherkaoui','Anglais 6',12.0,11.0),
    ('etu_cherkaoui','Analyse Financière',10.0,11.0),('etu_cherkaoui','Droit des Affaires',11.0,10.0),
    ('etu_cherkaoui',"Initiation à la Recherche",11.5,12.0),('etu_cherkaoui','PFA',12.0,12.0),
    # Hamza Drissi IIR-G2 ~10
    ('etu_drissi','Programmation Orientée Objet 2',10.0,10.5),('etu_drissi','TP POO',9.5,10.5),
    ('etu_drissi','Conception Orientée Objet',9.0,10.0),('etu_drissi',"TCP/IP & Couches Applicatives",10.5,11.0),
    ('etu_drissi','Réseaux Locaux & Interconnexion',9.5,10.5),('etu_drissi',"Système d'Exploitation 4 (UNIX)",10.0,9.5),
    ('etu_drissi','SQL Server',11.0,10.0),('etu_drissi','Analyse de Données',9.0,10.0),
    ('etu_drissi','Programmation Linéaire',9.5,10.0),('etu_drissi','Anglais 6',10.5,11.0),
    ('etu_drissi','Analyse Financière',9.0,10.0),('etu_drissi','Droit des Affaires',10.0,9.5),
    ('etu_drissi',"Initiation à la Recherche",10.5,11.0),('etu_drissi','PFA',11.0,11.0),
    # Salma El Hanchi IIR-G2 ~7.5
    ('etu_elhanchi','Programmation Orientée Objet 2',7.0,8.0),('etu_elhanchi','TP POO',8.0,7.5),
    ('etu_elhanchi','Conception Orientée Objet',6.5,7.5),('etu_elhanchi',"TCP/IP & Couches Applicatives",7.5,8.5),
    ('etu_elhanchi','Réseaux Locaux & Interconnexion',6.0,7.0),('etu_elhanchi',"Système d'Exploitation 4 (UNIX)",8.0,7.0),
    ('etu_elhanchi','SQL Server',7.5,8.0),('etu_elhanchi','Analyse de Données',6.5,7.5),
    ('etu_elhanchi','Programmation Linéaire',7.0,6.5),('etu_elhanchi','Anglais 6',9.0,8.0),
    ('etu_elhanchi','Analyse Financière',7.0,8.0),('etu_elhanchi','Droit des Affaires',8.0,7.0),
    ('etu_elhanchi',"Initiation à la Recherche",8.5,9.0),('etu_elhanchi','PFA',9.0,9.0),
    # Anas Filali IIR-G2 ~18
    ('etu_filali','Programmation Orientée Objet 2',18.5,19.0),('etu_filali','TP POO',19.0,18.5),
    ('etu_filali','Conception Orientée Objet',18.0,18.5),('etu_filali',"TCP/IP & Couches Applicatives",17.5,18.0),
    ('etu_filali','Réseaux Locaux & Interconnexion',18.0,18.5),('etu_filali',"Système d'Exploitation 4 (UNIX)",17.0,18.0),
    ('etu_filali','SQL Server',18.5,19.0),('etu_filali','Analyse de Données',18.0,17.5),
    ('etu_filali','Programmation Linéaire',17.5,18.0),('etu_filali','Anglais 6',18.0,17.0),
    ('etu_filali','Analyse Financière',16.0,17.0),('etu_filali','Droit des Affaires',17.0,18.0),
    ('etu_filali',"Initiation à la Recherche",18.0,19.0),('etu_filali','PFA',19.0,19.0),
    # Hajar Ghazali GC-G1 ~16
    ('etu_ghazali','Résistance des Matériaux II',16.0,17.0),('etu_ghazali','TP RDM II',17.0,16.5),
    ('etu_ghazali','Méthode des Éléments Finis',15.5,16.5),('etu_ghazali','TP Méthode des Éléments Finis',16.0,15.5),
    ('etu_ghazali','Hydraulique Appliquée',15.0,16.0),('etu_ghazali','Topographie',16.5,17.0),
    ('etu_ghazali','Gestion des Entreprises',14.0,15.0),('etu_ghazali','Comptabilité Analytique',15.0,14.5),
    ('etu_ghazali','Droit des Contrats',14.5,15.5),('etu_ghazali','Anglais 6',16.0,15.0),
    ('etu_ghazali','Procédés Généraux de Construction',15.5,16.0),('etu_ghazali','Recherche Opérationnelle',15.0,16.0),
    ('etu_ghazali','TEC 4',14.0,15.0),
    # Yassine Hassani GC-G1 ~13
    ('etu_hassani','Résistance des Matériaux II',13.0,14.0),('etu_hassani','TP RDM II',12.5,13.5),
    ('etu_hassani','Méthode des Éléments Finis',13.0,12.5),('etu_hassani','TP Méthode des Éléments Finis',12.0,13.0),
    ('etu_hassani','Hydraulique Appliquée',13.5,14.0),('etu_hassani','Topographie',12.0,13.0),
    ('etu_hassani','Gestion des Entreprises',13.0,12.0),('etu_hassani','Comptabilité Analytique',12.5,13.0),
    ('etu_hassani','Droit des Contrats',11.5,12.5),('etu_hassani','Anglais 6',13.0,12.0),
    ('etu_hassani','Procédés Généraux de Construction',13.5,14.0),('etu_hassani','Recherche Opérationnelle',12.0,13.0),
    ('etu_hassani','TEC 4',12.0,13.0),
    # Nour Idrissi GC-G1 ~11
    ('etu_idrissi','Résistance des Matériaux II',11.0,11.5),('etu_idrissi','TP RDM II',10.5,11.0),
    ('etu_idrissi','Méthode des Éléments Finis',10.0,11.0),('etu_idrissi','TP Méthode des Éléments Finis',11.0,10.5),
    ('etu_idrissi','Hydraulique Appliquée',11.5,12.0),('etu_idrissi','Topographie',10.0,11.0),
    ('etu_idrissi','Gestion des Entreprises',11.0,10.0),('etu_idrissi','Comptabilité Analytique',10.5,11.5),
    ('etu_idrissi','Droit des Contrats',10.0,11.0),('etu_idrissi','Anglais 6',12.0,11.0),
    ('etu_idrissi','Procédés Généraux de Construction',11.0,12.0),('etu_idrissi','Recherche Opérationnelle',10.5,11.0),
    ('etu_idrissi','TEC 4',11.0,12.0),
    # Khalid Jamai GC-G2 ~10
    ('etu_jamai','Résistance des Matériaux II',10.0,10.5),('etu_jamai','TP RDM II',9.5,10.0),
    ('etu_jamai','Méthode des Éléments Finis',9.0,10.0),('etu_jamai','TP Méthode des Éléments Finis',10.0,9.5),
    ('etu_jamai','Hydraulique Appliquée',10.5,11.0),('etu_jamai','Topographie',9.5,10.5),
    ('etu_jamai','Gestion des Entreprises',10.0,9.5),('etu_jamai','Comptabilité Analytique',10.5,10.0),
    ('etu_jamai','Droit des Contrats',9.0,10.0),('etu_jamai','Anglais 6',11.0,10.0),
    ('etu_jamai','Procédés Généraux de Construction',10.0,11.0),('etu_jamai','Recherche Opérationnelle',10.5,9.5),
    ('etu_jamai','TEC 4',10.0,11.0),
    # Rania Kettani GC-G2 ~8
    ('etu_kettani','Résistance des Matériaux II',7.5,8.5),('etu_kettani','TP RDM II',8.0,7.5),
    ('etu_kettani','Méthode des Éléments Finis',6.5,7.5),('etu_kettani','TP Méthode des Éléments Finis',7.0,8.0),
    ('etu_kettani','Hydraulique Appliquée',8.5,9.0),('etu_kettani','Topographie',7.0,8.0),
    ('etu_kettani','Gestion des Entreprises',9.0,8.0),('etu_kettani','Comptabilité Analytique',8.0,7.5),
    ('etu_kettani','Droit des Contrats',8.5,9.0),('etu_kettani','Anglais 6',9.5,9.0),
    ('etu_kettani','Procédés Généraux de Construction',7.5,8.5),('etu_kettani','Recherche Opérationnelle',8.0,7.0),
    ('etu_kettani','TEC 4',9.0,8.5),
    # Soufiane Lahrizi GC-G2 ~17
    ('etu_lahrizi','Résistance des Matériaux II',17.5,18.0),('etu_lahrizi','TP RDM II',18.0,17.5),
    ('etu_lahrizi','Méthode des Éléments Finis',17.0,18.0),('etu_lahrizi','TP Méthode des Éléments Finis',17.5,17.0),
    ('etu_lahrizi','Hydraulique Appliquée',16.5,17.5),('etu_lahrizi','Topographie',18.0,17.5),
    ('etu_lahrizi','Gestion des Entreprises',15.5,16.5),('etu_lahrizi','Comptabilité Analytique',16.0,17.0),
    ('etu_lahrizi','Droit des Contrats',15.5,16.5),('etu_lahrizi','Anglais 6',17.0,16.0),
    ('etu_lahrizi','Procédés Généraux de Construction',17.5,18.0),('etu_lahrizi','Recherche Opérationnelle',16.5,17.5),
    ('etu_lahrizi','TEC 4',16.0,17.0),
]

all_matieres = {**mat_iir, **mat_gc}
nb = 0
for etu_key, mat_nom, cc, examen in all_notes:
    note, created = Note.objects.get_or_create(etudiant=etu_obj[etu_key], matiere=all_matieres[mat_nom],
        defaults={'note_cc': Decimal(str(cc)), 'note_examen': Decimal(str(examen))})
    if not created:
        note.note_cc = Decimal(str(cc)); note.note_examen = Decimal(str(examen)); note.save()
    nb += 1
print(f"✔ {nb} notes générées")

print("\n" + "="*55)
print("✅  PRÊT — http://127.0.0.1:8000")
print("="*55)
print("\nPROFESSEURS (mdp: prof1234)")
print("  prof_benali / prof_elkarimi / prof_fassi / prof_alaoui")
print("  prof_tahiri / prof_benkirane / prof_chraibi")
print("\nÉTUDIANTS IIR-G1 (mdp: etu1234) — bons résultats")
print("  etu_aarab / etu_bensouda / etu_cherkaoui")
print("ÉTUDIANTS IIR-G2 (mdp: etu1234) — résultats mixtes")
print("  etu_drissi / etu_elhanchi / etu_filali")
print("ÉTUDIANTS GC-G1 (mdp: etu1234) — bons résultats")
print("  etu_ghazali / etu_hassani / etu_idrissi")
print("ÉTUDIANTS GC-G2 (mdp: etu1234) — résultats mixtes")
print("  etu_jamai / etu_kettani / etu_lahrizi\n")
