# -*- coding: utf-8 -*-
# Centre Supro - Etape 7b : informations scolaires des eleves (module supro_contacts)
# Usage (PowerShell, dans C:\odoo-dev\odoo avec le venv actif) :
#   Get-Content C:\odoo-dev\projet-supro\scripts\fill_scolarite.py | python odoo-bin shell -c odoo.conf -d supro --no-http
# Re-executable. Necessite le module supro_contacts installe.

Partner = env["res.partner"]
if "niveau_scolaire" not in Partner._fields:
    raise Exception("Le module supro_contacts n'est pas installe.")

tag_eleve = env["res.partner.category"].search([("name", "in", ["\u00c9l\u00e8ve", "Eleve"])], limit=1)

ELEVES = [
    # nom,              niveau, lycee,                    parent,                       tel parent
    ("Adam El Idrissi", "2bac", "Lyc\u00e9e Mohammed V",       "M. Hassan El Idrissi",       "+212 661 000 101"),
    ("Yasmine Tazi",    "1bac", "Lyc\u00e9e Al Khansaa",       "Mme Na\u00efma Tazi",             "+212 661 000 102"),
    ("Ilyas Berrada",   "tc",   "Lyc\u00e9e Ibn Khaldoun",     "M. Karim Berrada",           "+212 661 000 103"),
    ("Hiba Chraibi",    "2bac", "Lyc\u00e9e Al Khansaa",       "Mme Souad Chraibi",          "+212 661 000 104"),
    ("Rayan Ouazzani",  "1bac", "Lyc\u00e9e Mohammed V",       "M. Rachid Ouazzani",         "+212 661 000 105"),
    ("Yassine Alaoui",  "2bac", "Lyc\u00e9e Ibn Toumert",      "Mme Fatima Zahra Alaoui",    "+212 600 000 301"),
]

for name, niveau, lycee, parent, tel in ELEVES:
    p = Partner.search([("name", "=", name), ("is_company", "=", False)], limit=1)
    if not p:
        print("[!!] Introuvable : %s" % name)
        continue
    vals = {"niveau_scolaire": niveau, "lycee": lycee, "nom_parent": parent,
            "telephone_parent": tel, "parent_id": False}
    if tag_eleve:
        vals["category_id"] = [(4, tag_eleve.id)]
    p.write(vals)
    print("[OK] %-18s %-5s %-20s parent : %s" % (name, niveau, lycee, parent))

env.cr.commit()
print("Termine : %d eleves completes." % len(ELEVES))
