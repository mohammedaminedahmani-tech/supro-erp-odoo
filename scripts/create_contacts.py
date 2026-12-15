# -*- coding: utf-8 -*-
# Centre Supro - Etape 4a : creation des contacts (eleves + fournisseurs)
# Usage (PowerShell, dans C:\odoo-dev\odoo avec le venv actif) :
#   Get-Content C:\odoo-dev\projet-supro\scripts\create_contacts.py | python odoo-bin shell -c odoo.conf -d supro --no-http
# Re-executable : les contacts existants (meme nom) sont mis a jour, pas dupliques.

Partner = env["res.partner"]
Category = env["res.partner.category"]
morocco = env.ref("base.ma")


def get_tag(name):
    tag = Category.search([("name", "=", name)], limit=1)
    if not tag:
        tag = Category.create({"name": name})
    return tag


tag_eleve = get_tag("Eleve")
tag_fournisseur = get_tag("Fournisseur")

# --- Eleves (clients) -------------------------------------------------------
ELEVES = [
    {"name": "Adam El Idrissi", "phone": "+212 600 000 101", "email": "adam.elidrissi@exemple.ma"},
    {"name": "Yasmine Tazi",    "phone": "+212 600 000 102", "email": "yasmine.tazi@exemple.ma"},
    {"name": "Ilyas Berrada",   "phone": "+212 600 000 103", "email": "ilyas.berrada@exemple.ma"},
    {"name": "Hiba Chraibi",    "phone": "+212 600 000 104", "email": "hiba.chraibi@exemple.ma"},
    {"name": "Rayan Ouazzani",  "phone": "+212 600 000 105", "email": "rayan.ouazzani@exemple.ma"},
]

# --- Fournisseurs -------------------------------------------------------------
FOURNISSEURS = [
    {"name": "Imprimerie Al Maarif Print", "is_company": True,
     "street": "12, Rue Abou Bakr Seddik, Maarif", "phone": "+212 522 10 10 10",
     "email": "contact@almaarifprint.ma", "comment": "Impression des guides de preparation 2Bac"},
    {"name": "Papeterie Casa Bureau", "is_company": True,
     "street": "48, Boulevard Zerktouni", "phone": "+212 522 20 20 20",
     "email": "ventes@casabureau.ma", "comment": "Marqueurs, ramettes de papier A4"},
    {"name": "InfoTech Maroc", "is_company": True,
     "street": "7, Rue Ahmed Touki", "phone": "+212 522 30 30 30",
     "email": "commandes@infotechmaroc.ma", "comment": "Cartouches d'encre pour l'imprimante du centre"},
    {"name": "Karim Benjelloun", "is_company": False,
     "street": "25, Rue Ibnou Mounir", "phone": "+212 661 40 40 40",
     "email": "k.benjelloun@exemple.ma", "comment": "Proprietaire du local - loyer mensuel"},
    {"name": "Net Pro Services", "is_company": True,
     "street": "90, Rue Mustapha El Maani", "phone": "+212 522 50 50 50",
     "email": "contact@netpro.ma", "comment": "Societe de nettoyage - menage mensuel"},
]


def upsert(vals):
    partner = Partner.search([("name", "=", vals["name"])], limit=1)
    if partner:
        partner.write(vals)
        return partner, "mis a jour"
    return Partner.create(vals), "cree"


for e in ELEVES:
    vals = dict(e, is_company=False, city="Casablanca", country_id=morocco.id,
                customer_rank=1, category_id=[(6, 0, [tag_eleve.id])])
    p, action = upsert(vals)
    print("[OK] Eleve       : %-28s %s" % (p.name, action))

for f in FOURNISSEURS:
    vals = dict(f, city="Casablanca", zip="20000", country_id=morocco.id,
                supplier_rank=1, category_id=[(6, 0, [tag_fournisseur.id])])
    p, action = upsert(vals)
    print("[OK] Fournisseur : %-28s %s" % (p.name, action))

env.cr.commit()
print("Termine : %d eleves, %d fournisseurs." % (len(ELEVES), len(FOURNISSEURS)))