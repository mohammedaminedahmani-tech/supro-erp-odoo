# -*- coding: utf-8 -*-
# Centre Supro - Etape 8 : jeu d'essai du module supro_soutien
#   - droits : Direction = Responsable, Salma = Secretariat, Mehdi Lahlou = Professeur (nouvel utilisateur)
#   - 9 creneaux ouverts, inscriptions des 6 eleves (septembre 2026 -> juin 2027)
#   - echeances generees automatiquement, paiements de septembre a decembre (avec quelques retards)
# Usage (PowerShell, dans C:\odoo-dev\odoo avec le venv actif) :
#   Get-Content C:\odoo-dev\projet-supro\scripts\supro_demo.py | python odoo-bin shell -c odoo.conf -d supro --no-http
# Re-executable : ce qui existe deja est retrouve, pas duplique.
from datetime import date

env = env(context=dict(env.context, lang="fr_FR", tz="Africa/Casablanca"))
Users = env["res.users"].with_context(no_reset_password=True)
GF = "group_ids" if "group_ids" in Users._fields else "groups_id"
Emp = env["hr.employee"]
Creneau = env["supro.creneau"]
Inscription = env["supro.inscription"]


def ref(x):
    return env.ref(x)


# ---------------------------------------------------------------- 1. Droits
admin = ref("base.user_admin")
admin.write({GF: [(4, ref("supro_soutien.group_supro_responsable").id)]})
salma = Users.search([("login", "=", "secretariat@supro.ma")], limit=1)
salma.write({GF: [(4, ref("supro_soutien.group_supro_secretariat").id)]})
print("[OK] Droits     : Direction = Responsable, Salma = Secretariat")

mehdi = Emp.search([("name", "=", "Mehdi Lahlou")], limit=1)
prof_user = Users.search([("login", "=", "m.lahlou@supro.ma")], limit=1)
if not prof_user:
    prof_user = Users.create({
        "name": "Mehdi Lahlou", "login": "m.lahlou@supro.ma", "email": "m.lahlou@supro.ma",
        "partner_id": mehdi.work_contact_id.id or False,
        "tz": "Africa/Casablanca", "lang": "fr_FR",
        GF: [(6, 0, [ref("base.group_user").id, ref("supro_soutien.group_supro_professeur").id])],
    })
prof_user.password = "odoo"
mehdi.user_id = prof_user
print("[OK] Utilisateur: m.lahlou@supro.ma / odoo (role Professeur, lie a l'employe Mehdi Lahlou)")


# ---------------------------------------------------------------- 2. Creneaux
def produit(code):
    p = env["product.product"].search([("default_code", "=", code)], limit=1)
    if not p:
        raise Exception("Produit introuvable : %s (lancer create_products.py)" % code)
    return p


def prof(nom):
    return Emp.search([("name", "=", nom)], limit=1)


CRENEAUX = [
    # code produit,  professeur,      jour, debut, fin,  salle,     capacite
    ("C-MATH-2BAC",  "Mehdi Lahlou",  "5",  9.0,  11.0, "Salle A", 10),
    ("C-MATH-1BAC",  "Mehdi Lahlou",  "2",  17.0, 19.0, "Salle A", 10),
    ("C-MATH-TC",    "Mehdi Lahlou",  "3",  17.0, 19.0, "Salle A", 10),
    ("C-PC-2BAC",    "Nadia Fassi",   "5",  11.0, 13.0, "Salle B", 10),
    ("C-PC-1BAC",    "Nadia Fassi",   "1",  17.0, 19.0, "Salle B", 8),
    ("C-SVT-2BAC",   "Sanaa Kettani", "6",  10.0, 12.0, "Salle B", 8),
    ("C-FR-1BAC",    "Leila Amrani",  "0",  18.0, 20.0, "Salle C", 12),
    ("C-ANG-TC",     "Hamza Rami",    "4",  18.0, 20.0, "Salle C", 12),
    ("C-ANG-2BAC",   "Hamza Rami",    "6",  14.0, 16.0, "Salle C", 2),   # petit groupe -> complet
]
C = {}
for code, nom_prof, jour, debut, fin, salle, cap in CRENEAUX:
    p, pr = produit(code), prof(nom_prof)
    c = Creneau.search([("product_id", "=", p.id), ("professeur_id", "=", pr.id), ("jour", "=", jour)], limit=1)
    vals = {"product_id": p.id, "professeur_id": pr.id, "jour": jour, "heure_debut": debut,
            "heure_fin": fin, "salle": salle, "capacite": cap}
    if c:
        c.write(vals)
    else:
        c = Creneau.create(vals)
    if c.state != "ouvert":
        c.action_ouvrir()
    C[code] = c
    print("[OK] Creneau    : %s (capacite %d)" % (c.name, cap))

# ---------------------------------------------------------------- 3. Inscriptions
def eleve(nom):
    return env["res.partner"].search([("name", "=", nom), ("est_eleve", "=", True)], limit=1)


S00001 = env["sale.order"].search([("name", "=", "S00001")], limit=1)
DEBUT, FIN = date(2026, 9, 1), date(2027, 6, 30)
INSCRIPTIONS = [
    # eleve,            creneau,       debut
    ("Adam El Idrissi", "C-MATH-2BAC", DEBUT),
    ("Adam El Idrissi", "C-PC-2BAC",   DEBUT),
    ("Adam El Idrissi", "C-ANG-2BAC",  DEBUT),
    ("Hiba Chraibi",    "C-MATH-2BAC", DEBUT),
    ("Hiba Chraibi",    "C-SVT-2BAC",  DEBUT),
    ("Hiba Chraibi",    "C-ANG-2BAC",  DEBUT),
    ("Yasmine Tazi",    "C-MATH-1BAC", DEBUT),
    ("Yasmine Tazi",    "C-FR-1BAC",   DEBUT),
    ("Rayan Ouazzani",  "C-PC-1BAC",   date(2026, 10, 1)),
    ("Rayan Ouazzani",  "C-MATH-1BAC", date(2026, 10, 1)),
    ("Ilyas Berrada",   "C-MATH-TC",   DEBUT),
    ("Ilyas Berrada",   "C-ANG-TC",    DEBUT),
    ("Yassine Alaoui",  "C-MATH-2BAC", date(2026, 12, 1)),
    ("Yassine Alaoui",  "C-PC-2BAC",   date(2026, 12, 1)),
]
for nom, code, debut in INSCRIPTIONS:
    e, c = eleve(nom), C[code]
    ins = Inscription.search([("eleve_id", "=", e.id), ("creneau_id", "=", c.id),
                              ("state", "!=", "annulee")], limit=1)
    if not ins:
        vals = {"eleve_id": e.id, "creneau_id": c.id, "date_debut": debut, "date_fin": FIN,
                "tarif_mensuel": c.tarif_mensuel}
        if nom == "Yassine Alaoui" and S00001:
            vals["sale_order_id"] = S00001.id
        ins = Inscription.create(vals)
    if ins.state == "brouillon":
        ins.action_confirmer()
    print("[OK] Inscription: %s  %-16s %-28s %d echeances" % (ins.name, nom, c.matiere_cours, len(ins.echeance_ids)))

# ---------------------------------------------------------------- 4. Paiements
# Regle : septembre -> novembre payes le 3 du mois, decembre paye pour Adam, Hiba et Yassine.
# Retards volontaires : Ilyas n'a pas paye octobre et novembre, Rayan n'a pas paye novembre.
NON_PAYES = {("Ilyas Berrada", 10), ("Ilyas Berrada", 11), ("Rayan Ouazzani", 11)}
PAYE_DECEMBRE = {"Adam El Idrissi", "Hiba Chraibi", "Yassine Alaoui"}
MODES = ["especes", "especes", "virement", "cheque"]
today = date(2026, 12, 3)
n_payes = 0
for k, ins in enumerate(Inscription.search([("state", "=", "active")])):
    for e in ins.echeance_ids.filtered(lambda x: x.state == "a_payer"):
        nom, m = ins.eleve_id.name, e.mois.month
        if e.mois > today:
            continue
        if m == 12 and nom not in PAYE_DECEMBRE:
            continue
        if (nom, m) in NON_PAYES:
            continue
        jour = 2 if m == 12 else 3
        e.write({"mode_paiement": MODES[k % len(MODES)], "date_paiement": e.mois.replace(day=jour)})
        e.action_payer()
        n_payes += 1
print("[OK] Paiements  : %d echeances payees" % n_payes)

env.cr.commit()
Ech = env["supro.echeance"]
print("---- Synthese ----")
print("Creneaux ouverts       : %d" % Creneau.search_count([("state", "=", "ouvert")]))
print("Inscriptions actives   : %d" % Inscription.search_count([("state", "=", "active")]))
print("Echeances payees       : %d" % Ech.search_count([("state", "=", "payee")]))
print("Echeances en retard    : %d" % Ech.search_count([("en_retard", "=", True)]))
print("Termine.")
