# -*- coding: utf-8 -*-
# Centre Supro - Creation des utilisateurs et de leurs roles
# Usage (PowerShell, dans C:\odoo-dev\odoo avec le venv actif) :
#   Get-Content C:\odoo-dev\projet-supro\scripts\create_users.py | python odoo-bin shell -c odoo.conf -d supro --no-http
# Le script est re-executable : il met a jour les utilisateurs s'ils existent deja.

USERS = [
    {
        "name": "Salma Bennani",
        "login": "secretariat@supro.ma",
        "role": "Secretariat / Accueil",
        "groups": [
            "base.group_user",                           # Utilisateur interne
            "base.group_partner_manager",                # Creation des contacts (eleves, parents)
            "sales_team.group_sale_salesman_all_leads",  # Ventes + CRM : tous les documents
            "account.group_account_invoice",             # Facturation
            "stock.group_stock_user",                    # Inventaire : utilisateur
        ],
    },
    {
        "name": "Youssef Alami",
        "login": "achats@supro.ma",
        "role": "Achats / Logistique",
        "groups": [
            "base.group_user",              # Utilisateur interne
            "base.group_partner_manager",   # Creation des contacts (fournisseurs)
            "purchase.group_purchase_user", # Achats : utilisateur
            "stock.group_stock_manager",    # Inventaire : administrateur
        ],
    },
]

DEFAULT_PASSWORD = "odoo"

Users = env["res.users"].with_context(no_reset_password=True)
# Odoo 19 a renomme groups_id en group_ids : on gere les deux cas
GROUP_FIELD = "group_ids" if "group_ids" in Users._fields else "groups_id"

for data in USERS:
    group_ids = [env.ref(xmlid).id for xmlid in data["groups"]]
    vals = {
        "name": data["name"],
        "login": data["login"],
        "email": data["login"],
        "tz": "Africa/Casablanca",
        "lang": "fr_FR",
        GROUP_FIELD: [(6, 0, group_ids)],
    }
    user = Users.search([("login", "=", data["login"])], limit=1)
    if user:
        user.write(vals)
        action = "mis a jour"
    else:
        user = Users.create(vals)
        action = "cree"
    user.password = DEFAULT_PASSWORD
    print("[OK] %s (%s) %s - role : %s" % (data["name"], data["login"], action, data["role"]))

env.cr.commit()
print("Termine : %d utilisateur(s) traite(s)." % len(USERS))