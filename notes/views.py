"""
views.py — GesNotes
"""
import csv
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login, logout, authenticate
from django.contrib import messages
from django.http import HttpResponse
from django.db.models import Avg
from .models import Note
from academic.models import Module, Matiere, Filiere, Groupe
from users.models import Etudiant, Professeur
from decimal import Decimal


# ══════════════════════════════════════════════════════
#  HELPERS
# ══════════════════════════════════════════════════════

def _moyenne_etudiant_module(etudiant, module):
    notes = Note.objects.filter(etudiant=etudiant, matiere__module=module)
    tc = sum(n.matiere.coefficient for n in notes if n.moyenne is not None)
    tw = sum(float(n.moyenne) * n.matiere.coefficient for n in notes if n.moyenne is not None)
    return round(tw / tc, 2) if tc > 0 else None


def _classement_module(module, etudiant_connecte=None):
    etudiants = Etudiant.objects.filter(filiere=module.filiere).select_related('user', 'groupe')
    classement = []
    for etu in etudiants:
        moy = _moyenne_etudiant_module(etu, module)
        classement.append({
            'etudiant': etu,
            'moyenne' : moy,
            'est_moi' : etudiant_connecte is not None and etu.id == etudiant_connecte.id,
        })
    classement.sort(key=lambda x: x['moyenne'] or 0, reverse=True)
    for i, item in enumerate(classement):
        item['rang'] = i + 1
    return classement


def _classement_groupe(groupe, matieres, etudiant_connecte=None):
    """Classement des étudiants d'un groupe pour une liste de matières."""
    etudiants = groupe.etudiants.select_related('user')
    classement = []
    for etu in etudiants:
        notes = Note.objects.filter(etudiant=etu, matiere__in=matieres, moyenne__isnull=False)
        tc = sum(n.matiere.coefficient for n in notes)
        tw = sum(float(n.moyenne) * n.matiere.coefficient for n in notes)
        moy = round(tw / tc, 2) if tc > 0 else None
        classement.append({
            'etudiant': etu,
            'moyenne' : moy,
            'est_moi' : etudiant_connecte is not None and etu.id == etudiant_connecte.id,
        })
    classement.sort(key=lambda x: x['moyenne'] or 0, reverse=True)
    for i, item in enumerate(classement):
        item['rang'] = i + 1
    return classement


def _get_prof_groupes_sidebar(professeur):
    """Retourne les groupes + matières du prof pour la sidebar."""
    matieres = professeur.matieres.all().select_related('module__filiere')
    filiere_ids = set(m.module.filiere_id for m in matieres)
    groupes_sidebar = []
    for filiere_id in filiere_ids:
        groupes = Groupe.objects.filter(filiere_id=filiere_id).prefetch_related('etudiants')
        for groupe in groupes:
            mats = [m for m in matieres if m.module.filiere_id == filiere_id]
            groupes_sidebar.append({'groupe': groupe, 'matieres': mats})
    return groupes_sidebar


# ══════════════════════════════════════════════════════
#  AUTHENTIFICATION
# ══════════════════════════════════════════════════════

def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        user = authenticate(request, username=request.POST['username'], password=request.POST['password'])
        if user:
            login(request, user)
            return redirect('dashboard')
        messages.error(request, "Nom d'utilisateur ou mot de passe incorrect.")
    return render(request, 'notes/login.html')


def logout_view(request):
    logout(request)
    return redirect('login')


# ══════════════════════════════════════════════════════
#  DASHBOARD ROUTEUR
# ══════════════════════════════════════════════════════

@login_required
def dashboard(request):
    user = request.user
    if user.is_etudiant():
        return redirect('etudiant_dashboard')
    elif user.is_professeur():
        return redirect('professeur_dashboard')
    else:
        return redirect('admin_dashboard')


# ══════════════════════════════════════════════════════
#  ESPACE ÉTUDIANT
# ══════════════════════════════════════════════════════

@login_required
def etudiant_dashboard(request):
    etudiant = get_object_or_404(Etudiant, user=request.user)
    notes    = Note.objects.filter(etudiant=etudiant).select_related('matiere__module')

    modules_data = {}
    for note in notes:
        module = note.matiere.module
        if module.id not in modules_data:
            modules_data[module.id] = {'module': module, 'notes': [], 'moyenne_module': None, 'classement': []}
        modules_data[module.id]['notes'].append(note)

    for mid, data in modules_data.items():
        tc = sum(n.matiere.coefficient for n in data['notes'] if n.moyenne is not None)
        tw = sum(float(n.moyenne) * n.matiere.coefficient for n in data['notes'] if n.moyenne is not None)
        if tc > 0:
            data['moyenne_module'] = round(tw / tc, 2)
        data['classement'] = _classement_module(data['module'], etudiant)

    total_coef_mod = sum(d['module'].coefficient for d in modules_data.values() if d['moyenne_module'] is not None)
    moyenne_generale = None
    if total_coef_mod > 0:
        moyenne_generale = round(
            sum(d['moyenne_module'] * d['module'].coefficient for d in modules_data.values() if d['moyenne_module'] is not None)
            / total_coef_mod, 2
        )

    matieres_danger = sum(1 for d in modules_data.values() for n in d['notes'] if n.moyenne is not None and float(n.moyenne) < 10)

    return render(request, 'notes/etudiant_dashboard.html', {
        'etudiant'        : etudiant,
        'modules_data'    : list(modules_data.values()),
        'moyenne_generale': moyenne_generale,
        'matieres_danger' : matieres_danger,
        'total_notes'     : notes.count(),
    })


@login_required
def profil_etudiant(request):
    etudiant   = get_object_or_404(Etudiant, user=request.user)
    notes      = Note.objects.filter(etudiant=etudiant, moyenne__isnull=False)
    meilleures = notes.order_by('-moyenne')[:3]
    pires      = notes.order_by('moyenne')[:3]
    return render(request, 'notes/profil.html', {
        'etudiant'  : etudiant,
        'nb_notes'  : notes.count(),
        'meilleures': meilleures,
        'pires'     : pires,
    })


@login_required
def simulation_moyenne(request):
    etudiant = get_object_or_404(Etudiant, user=request.user)
    notes    = Note.objects.filter(etudiant=etudiant, note_cc__isnull=False).select_related('matiere')
    resultat = None

    if request.method == 'POST':
        note  = get_object_or_404(Note, id=request.POST.get('note_id'), etudiant=etudiant)
        cible = float(request.POST.get('cible', 10))
        if note.note_cc is not None:
            examen_requis = (cible - 0.4 * float(note.note_cc)) / 0.6
            resultat = {
                'matiere'      : note.matiere,
                'note_cc'      : note.note_cc,
                'cible'        : cible,
                'examen_requis': round(min(max(examen_requis, 0), 20), 2),
                'impossible'   : examen_requis > 20,
                'deja_acquis'  : examen_requis < 0,
            }

    return render(request, 'notes/simulation.html', {'notes': notes, 'resultat': resultat})


# ══════════════════════════════════════════════════════
#  ESPACE PROFESSEUR
# ══════════════════════════════════════════════════════

@login_required
def professeur_dashboard(request):
    professeur = get_object_or_404(Professeur, user=request.user)
    matieres   = professeur.matieres.all().select_related('module__filiere')
    filiere_ids = set(m.module.filiere_id for m in matieres)

    # Groupes avec leurs matières et stats
    groupes_data = []
    for filiere_id in filiere_ids:
        groupes = Groupe.objects.filter(filiere_id=filiere_id).select_related('filiere')
        mat_filiere = [m for m in matieres if m.module.filiere_id == filiere_id]
        for groupe in groupes:
            nb_etudiants = groupe.etudiants.count()
            nb_notes_complets = 0
            moyennes = []
            for etu in groupe.etudiants.select_related('user'):
                notes = Note.objects.filter(etudiant=etu, matiere__in=mat_filiere, note_cc__isnull=False, note_examen__isnull=False)
                if notes.count() == len(mat_filiere):
                    nb_notes_complets += 1
                notes_moy = Note.objects.filter(etudiant=etu, matiere__in=mat_filiere, moyenne__isnull=False)
                tc = sum(n.matiere.coefficient for n in notes_moy)
                tw = sum(float(n.moyenne) * n.matiere.coefficient for n in notes_moy)
                if tc > 0:
                    moyennes.append(round(tw / tc, 2))

            groupes_data.append({
                'groupe'      : groupe,
                'matieres'    : mat_filiere,
                'nb_etudiants': nb_etudiants,
                'nb_complets' : nb_notes_complets,
                'moyenne'     : round(sum(moyennes) / len(moyennes), 2) if moyennes else None,
                'taux_reussite': round(sum(1 for m in moyennes if m >= 10) / len(moyennes) * 100) if moyennes else None,
            })

    groupes_data.sort(key=lambda x: x['moyenne'] or 0, reverse=True)
    for i, g in enumerate(groupes_data):
        g['rang'] = i + 1

    # Top 5 étudiants
    top_etudiants = []
    for etudiant in Etudiant.objects.filter(filiere__in=filiere_ids).select_related('user', 'filiere', 'groupe'):
        notes = Note.objects.filter(etudiant=etudiant, matiere__in=matieres, moyenne__isnull=False)
        if notes.exists():
            tc = sum(n.matiere.coefficient for n in notes)
            tw = sum(float(n.moyenne) * n.matiere.coefficient for n in notes)
            moy = round(tw / tc, 2) if tc > 0 else None
            if moy:
                top_etudiants.append({'etudiant': etudiant, 'moyenne': moy, 'rang': 0})
    top_etudiants.sort(key=lambda x: x['moyenne'], reverse=True)
    for i, t in enumerate(top_etudiants):
        t['rang'] = i + 1

    meilleur_groupe = next((g for g in groupes_data if g['moyenne'] is not None), None)

    return render(request, 'notes/professeur_dashboard.html', {
        'professeur'    : professeur,
        'groupes_data'  : groupes_data,
        'top_etudiants' : top_etudiants,
        'meilleur_groupe': meilleur_groupe,
        'groupes_sidebar': _get_prof_groupes_sidebar(professeur),
    })


@login_required
def profil_professeur(request):
    professeur = get_object_or_404(Professeur, user=request.user)
    matieres   = professeur.matieres.all().select_related('module__filiere')
    filiere_ids = set(m.module.filiere_id for m in matieres)
    nb_etudiants = Etudiant.objects.filter(filiere__in=filiere_ids).count()
    nb_groupes   = Groupe.objects.filter(filiere__in=filiere_ids).count()

    return render(request, 'notes/profil_professeur.html', {
        'professeur'   : professeur,
        'matieres'     : matieres,
        'nb_etudiants' : nb_etudiants,
        'nb_groupes'   : nb_groupes,
        'groupes_sidebar': _get_prof_groupes_sidebar(professeur),
    })


@login_required
def saisir_notes_groupe(request, groupe_id, matiere_id):
    """Saisie des notes par groupe et par matière."""
    professeur = get_object_or_404(Professeur, user=request.user)
    matiere = get_object_or_404(Matiere, id=matiere_id, professeurs=professeur)
    groupe = get_object_or_404(Groupe, id=groupe_id, filiere=matiere.module.filiere)
    etudiants = groupe.etudiants.select_related('user').order_by('user__last_name')

    if request.method == 'POST':
        try:
            for etudiant in etudiants:
                cc_val = request.POST.get(f"cc_{etudiant.id}", "").strip()
                examen_val = request.POST.get(f"examen_{etudiant.id}", "").strip()

                # Si les deux champs sont vides, on ne crée pas une note vide
                if not cc_val and not examen_val:
                    continue

                note, _ = Note.objects.get_or_create(
                    etudiant=etudiant,
                    matiere=matiere
                )

                if cc_val:
                    note.note_cc = Decimal(cc_val)

                if examen_val:
                    note.note_examen = Decimal(examen_val)

                note.save()

            messages.success(request, f"Notes de {groupe.nom} enregistrées !")
            return redirect('saisir_notes_groupe', groupe_id=groupe_id, matiere_id=matiere_id)

        except Exception:
            messages.error(request, "Erreur : veuillez saisir des notes valides entre 0 et 20.")
            return redirect('saisir_notes_groupe', groupe_id=groupe_id, matiere_id=matiere_id)

    notes_dict = {
        n.etudiant_id: n
        for n in Note.objects.filter(matiere=matiere, etudiant__in=etudiants)
    }

    etudiants_notes = [
        (etudiant, notes_dict.get(etudiant.id))
        for etudiant in etudiants
    ]

    moyennes = [
        float(note.moyenne)
        for _, note in etudiants_notes
        if note and note.moyenne is not None
    ]

    stats_classe = None
    if moyennes:
        stats_classe = {
            'moyenne': round(sum(moyennes) / len(moyennes), 2),
            'max': max(moyennes),
            'min': min(moyennes),
            'nb_admis': sum(1 for m in moyennes if m >= 10),
            'taux_reussite': round(sum(1 for m in moyennes if m >= 10) / len(moyennes) * 100),
        }

    autres_groupes = Groupe.objects.filter(
        filiere=groupe.filiere
    ).exclude(id=groupe.id)

    return render(request, 'notes/saisir_notes.html', {
        'matiere': matiere,
        'groupe': groupe,
        'etudiants_notes': etudiants_notes,
        'stats_classe': stats_classe,
        'autres_groupes': autres_groupes,
        'groupes_sidebar': _get_prof_groupes_sidebar(professeur),
    })


@login_required
def export_notes_csv(request, matiere_id):
    professeur = get_object_or_404(Professeur, user=request.user)
    matiere    = get_object_or_404(Matiere, id=matiere_id, professeurs=professeur)
    etudiants  = Etudiant.objects.filter(filiere=matiere.module.filiere).select_related('user', 'groupe')
    notes_dict = {n.etudiant_id: n for n in Note.objects.filter(matiere=matiere)}

    response = HttpResponse(content_type='text/csv; charset=utf-8')
    response['Content-Disposition'] = f'attachment; filename="notes_{matiere.nom}.csv"'
    response.write('\ufeff')
    writer = csv.writer(response, delimiter=';')
    writer.writerow(['Groupe', 'Matricule', 'Nom', 'Prénom', 'Note CC', 'Note Examen', 'Moyenne'])
    for etudiant in etudiants:
        note = notes_dict.get(etudiant.id)
        writer.writerow([
            etudiant.groupe.nom if etudiant.groupe else '—',
            etudiant.matricule,
            etudiant.user.last_name,
            etudiant.user.first_name,
            note.note_cc     if note and note.note_cc     is not None else '',
            note.note_examen if note and note.note_examen is not None else '',
            note.moyenne     if note and note.moyenne     is not None else '',
        ])
    return response


@login_required
def classement_groupe(request, groupe_id):
    """Classement des étudiants d'un groupe, toutes matières confondues."""
    if request.user.is_etudiant():
        messages.error(request, "Accès réservé aux professeurs et administrateurs.")
        return redirect('etudiant_dashboard')
    groupe     = get_object_or_404(Groupe, id=groupe_id)
    professeur = None
    matieres   = []

    if request.user.is_professeur():
        professeur = get_object_or_404(Professeur, user=request.user)
        matieres   = list(professeur.matieres.filter(module__filiere=groupe.filiere))
    else:
        matieres = list(Matiere.objects.filter(module__filiere=groupe.filiere))

    classement = _classement_groupe(groupe, matieres)

    return render(request, 'notes/classement_groupe.html', {
        'groupe'    : groupe,
        'classement': classement,
        'matieres'  : matieres,
        'groupes_sidebar': _get_prof_groupes_sidebar(professeur) if professeur else [],
    })

#classement de tous les etudiants
@login_required
def classement_tous_etudiants(request):
    """Classement global de tous les étudiants des filières du prof."""
    if request.user.is_etudiant():
        messages.error(request, "Accès réservé aux professeurs et administrateurs.")
        return redirect('etudiant_dashboard')

    if request.user.is_professeur():
        professeur = get_object_or_404(Professeur, user=request.user)
        matieres   = professeur.matieres.all()
        filiere_ids = set(m.module.filiere_id for m in matieres)
        etudiants  = Etudiant.objects.filter(filiere__in=filiere_ids).select_related('user', 'filiere', 'groupe')
    else:
        etudiants = Etudiant.objects.all().select_related('user', 'filiere', 'groupe')
        matieres  = Matiere.objects.all()

    classement = []
    for etu in etudiants:
        notes = Note.objects.filter(etudiant=etu, moyenne__isnull=False)
        if notes.exists():
            tc = sum(n.matiere.coefficient for n in notes)
            tw = sum(float(n.moyenne) * n.matiere.coefficient for n in notes)
            moy = round(tw / tc, 2) if tc > 0 else None
            if moy:
                classement.append({'etudiant': etu, 'moyenne': moy})

    classement.sort(key=lambda x: x['moyenne'], reverse=True)
    for i, item in enumerate(classement):
        item['rang'] = i + 1

    return render(request, 'notes/classement_global.html', {
        'classement': classement,
        'titre'     : 'Classement général',
    })
# ══════════════════════════════════════════════════════
#  CLASSEMENT MODULE
# ══════════════════════════════════════════════════════

@login_required
def classement_module(request, module_id):
    if request.user.is_etudiant():
        messages.error(request, "Accès réservé aux professeurs et administrateurs.")
        return redirect('etudiant_dashboard')
    module = get_object_or_404(Module, id=module_id)
    etudiant_connecte = None
    if request.user.is_etudiant():
        try:
            etudiant_connecte = Etudiant.objects.get(user=request.user)
        except Etudiant.DoesNotExist:
            pass

    classement = _classement_module(module, etudiant_connecte)
    mon_rang   = next((item['rang'] for item in classement if item.get('est_moi')), None)

    return render(request, 'notes/classement.html', {
        'module'    : module,
        'classement': classement,
        'mon_rang'  : mon_rang,
    })


# ══════════════════════════════════════════════════════
#  ESPACE ADMIN
# ══════════════════════════════════════════════════════

@login_required
def admin_dashboard(request):
    if not request.user.is_admin():
        return redirect('dashboard')

    stats = {
        'nb_etudiants'  : Etudiant.objects.count(),
        'nb_professeurs': Professeur.objects.count(),
        'nb_filieres'   : Filiere.objects.count(),
        'nb_groupes'    : Groupe.objects.count(),
        'nb_matieres'   : Matiere.objects.count(),
        'nb_notes'      : Note.objects.filter(moyenne__isnull=False).count(),
    }

    top_etudiants_global = []
    for etudiant in Etudiant.objects.select_related('user', 'filiere', 'groupe').all():
        notes = Note.objects.filter(etudiant=etudiant, moyenne__isnull=False)
        if notes.exists():
            moy = notes.aggregate(m=Avg('moyenne'))['m']
            top_etudiants_global.append({'etudiant': etudiant, 'moyenne': round(float(moy), 2)})
    top_etudiants_global.sort(key=lambda x: x['moyenne'], reverse=True)
    for i, t in enumerate(top_etudiants_global):
        t['rang'] = i + 1

    groupes_classement = []
    for groupe in Groupe.objects.select_related('filiere').all():
        moys = []
        for etu in groupe.etudiants.all():
            notes = Note.objects.filter(etudiant=etu, moyenne__isnull=False)
            if notes.exists():
                moy = notes.aggregate(m=Avg('moyenne'))['m']
                moys.append(float(moy))
        if moys:
            groupes_classement.append({
                'groupe'       : groupe,
                'moyenne'      : round(sum(moys) / len(moys), 2),
                'nb_etudiants' : len(moys),
                'taux_reussite': round(sum(1 for m in moys if m >= 10) / len(moys) * 100),
            })
    groupes_classement.sort(key=lambda x: x['moyenne'], reverse=True)
    for i, g in enumerate(groupes_classement):
        g['rang'] = i + 1

    filieres_stats = []
    for filiere in Filiere.objects.all():
        moy = Note.objects.filter(etudiant__filiere=filiere, moyenne__isnull=False).aggregate(m=Avg('moyenne'))['m']
        filieres_stats.append({
            'filiere'     : filiere,
            'nb_etudiants': Etudiant.objects.filter(filiere=filiere).count(),
            'nb_groupes'  : filiere.groupes.count(),
            'moyenne'     : round(float(moy), 2) if moy else None,
        })

    return render(request, 'notes/admin_dashboard.html', {
        'stats'               : stats,
        'top_etudiants_global': top_etudiants_global,
        'groupes_classement'  : groupes_classement,
        'filieres_stats'      : filieres_stats,
    })
