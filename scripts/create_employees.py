# -*- coding: utf-8 -*-
# Centre Supro - Etape 4b : organisation (departements) + employes (professeurs et personnel)
# Usage (PowerShell, dans C:\odoo-dev\odoo avec le venv actif) :
#   Get-Content C:\odoo-dev\projet-supro\scripts\create_employees.py | python odoo-bin shell -c odoo.conf -d supro --no-http
# Re-executable : les enregistrements existants (meme nom) sont mis a jour, pas dupliques.
# Les accents sont ecrits en \uXXXX pour survivre au pipe PowerShell.

Department = env["hr.department"]
Employee = env["hr.employee"]
Users = env["res.users"]


def upsert(model, vals):
    rec = model.browse()
    # Un employe relie a un utilisateur est retrouve par cet utilisateur
    # (Odoo cree deja une fiche employe pour l'administrateur a l'installation de RH)
    if model._name == "hr.employee" and vals.get("user_id"):
        rec = model.search([("user_id", "=", vals["user_id"])], limit=1)
    if not rec:
        rec = model.search([("name", "=", vals["name"])], limit=1)
    if rec:
        rec.write(vals)
        return rec, "mis a jour"
    return model.create(vals), "cree"


# --- Departements -------------------------------------------------------------
dep_direction, a = upsert(Department, {"name": "Direction"})
print("[OK] Departement : %-30s %s" % (dep_direction.name, a))
dep_admin, a = upsert(Department, {"name": "Secr\u00e9tariat et Accueil", "parent_id": dep_direction.id})
print("[OK] Departement : %-30s %s" % (dep_admin.name, a))
dep_achats, a = upsert(Department, {"name": "Achats et Logistique", "parent_id": dep_direction.id})
print("[OK] Departement : %-30s %s" % (dep_achats.name, a))
dep_peda, a = upsert(Department, {"name": "P\u00e9dagogie", "parent_id": dep_direction.id})
print("[OK] Departement : %-30s %s" % (dep_peda.name, a))


def user(login):
    return Users.search([("login", "=", login)], limit=1)


# --- Personnel administratif (relie aux utilisateurs Odoo) -----------------------
directeur, a = upsert(Employee, {
    "name": "Direction Supro", "job_title": "Directeur du centre",
    "department_id": dep_direction.id, "work_email": "admin@supro.ma",
    "user_id": user("admin@supro.ma").id,
})
print("[OK] Employe     : %-30s %s" % (directeur.name, a))
dep_direction.manager_id = directeur

STAFF = [
    {"name": "Salma Bennani", "job_title": "Secr\u00e9taire - Accueil",
     "department_id": dep_admin.id, "work_email": "secretariat@supro.ma", "login": "secretariat@supro.ma"},
    {"name": "Youssef Alami", "job_title": "Responsable Achats et Logistique",
     "department_id": dep_achats.id, "work_email": "achats@supro.ma", "login": "achats@supro.ma"},
]
for s in STAFF:
    vals = {k: v for k, v in s.items() if k != "login"}
    vals.update(parent_id=directeur.id, user_id=user(s["login"]).id)
    e, a = upsert(Employee, vals)
    print("[OK] Employe     : %-30s %s" % (e.name, a))

# --- Professeurs --------------------------------------------------------------
PROFS = [
    {"name": "Mehdi Lahlou",   "job_title": "Professeur de Math\u00e9matiques",
     "work_email": "m.lahlou@supro.ma",  "mobile_phone": "+212 611 00 00 01"},
    {"name": "Nadia Fassi",    "job_title": "Professeure de Physique-Chimie",
     "work_email": "n.fassi@supro.ma",   "mobile_phone": "+212 611 00 00 02"},
    {"name": "Sanaa Kettani",  "job_title": "Professeure de SVT",
     "work_email": "s.kettani@supro.ma", "mobile_phone": "+212 611 00 00 03"},
    {"name": "Leila Amrani",   "job_title": "Professeure de Fran\u00e7ais",
     "work_email": "l.amrani@supro.ma",  "mobile_phone": "+212 611 00 00 04"},
    {"name": "Hamza Rami",     "job_title": "Professeur d'Anglais",
     "work_email": "h.rami@supro.ma",    "mobile_phone": "+212 611 00 00 05"},
]
for p in PROFS:
    vals = dict(p, department_id=dep_peda.id, parent_id=directeur.id)
    e, a = upsert(Employee, vals)
    print("[OK] Professeur  : %-30s %s" % (e.name, a))

dep_admin.manager_id = Employee.search([("name", "=", "Salma Bennani")], limit=1)
dep_achats.manager_id = Employee.search([("name", "=", "Youssef Alami")], limit=1)
dep_peda.manager_id = directeur

env.cr.commit()
print("Termine : 4 departements, %d employes administratifs, %d professeurs." % (len(STAFF) + 1, len(PROFS)))
