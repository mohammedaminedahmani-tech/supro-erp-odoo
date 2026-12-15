# -*- coding: utf-8 -*-
# Centre Supro - Etape 4d : pipeline CRM adapte + opportunites d'inscription
# Usage (PowerShell, dans C:\odoo-dev\odoo avec le venv actif) :
#   Get-Content C:\odoo-dev\projet-supro\scripts\create_crm.py | python odoo-bin shell -c odoo.conf -d supro --no-http
# Re-executable : etapes renommees, opportunites mises a jour (pas de doublon).
# Les accents sont ecrits en \uXXXX pour survivre au pipe PowerShell.
from datetime import timedelta
from odoo import fields

env = env(context=dict(env.context, lang="fr_FR"))
Lead = env["crm.lead"]
Stage = env["crm.stage"]
salma = env["res.users"].search([("login", "=", "secretariat@supro.ma")], limit=1)
today = fields.Date.context_today(Lead)

# --- 1. Equipe commerciale ----------------------------------------------------
team = env.ref("sales_team.team_sales_department")
team.write({"name": "Inscriptions", "user_id": salma.id})
if salma not in team.member_ids:
    team.write({"member_ids": [(4, salma.id)]})
print("[OK] Equipe     : %s (responsable : %s)" % (team.name, salma.name))

# --- 2. Etapes du pipeline adaptees au centre ---------------------------------
STAGES = [
    ("crm.stage_lead1", "Demande re\u00e7ue",       1, False),
    ("crm.stage_lead2", "S\u00e9ance d'essai",      2, False),
    ("crm.stage_lead3", "Devis envoy\u00e9",        3, False),
    ("crm.stage_lead4", "Inscrit",                  4, True),
]
STAGE = {}
for xmlid, name, seq, won in STAGES:
    st = env.ref(xmlid, raise_if_not_found=False)
    vals = {"name": name, "sequence": seq, "is_won": won}
    if st:
        st.write(vals)
    else:
        st = Stage.search([("name", "=", name)], limit=1) or Stage.create(vals)
    STAGE[seq] = st
    print("[OK] Etape      : %d. %s%s" % (seq, name, "  (gagne)" if won else ""))

# --- 3. Opportunites -------------------------------------------------------------
# expected_revenue = montant MENSUEL attendu (cours mensuels)
OPPS = [
    {
        "name": "Inscription Maths + Physique-Chimie 2Bac - Amine Saidi",
        "contact_name": "Mme Khadija Saidi (m\u00e8re d'Amine)",
        "phone": "+212 600 000 201", "email_from": "k.saidi@exemple.ma",
        "expected_revenue": 600.0, "probability": 20, "stage": 1, "priority": "2",
        "description": "Amine est en 2\u00e8me Bac Sciences Physiques. "
                       "La m\u00e8re souhaite Maths et Physique-Chimie, 2 s\u00e9ances/semaine.",
        "activity": ("mail.mail_activity_data_call", 1,
                     "Rappeler la m\u00e8re pour proposer les cr\u00e9neaux disponibles"),
    },
    {
        "name": "Pack scientifique 2Bac - Sara Lamrani",
        "contact_name": "Sara Lamrani",
        "phone": "+212 600 000 202", "email_from": "sara.lamrani@exemple.ma",
        "expected_revenue": 900.0, "probability": 50, "stage": 2, "priority": "3",
        "description": "Pack Maths + Physique-Chimie + SVT (2\u00e8me Bac SVT). "
                       "S\u00e9ance d'essai gratuite pr\u00e9vue samedi.",
        "activity": ("mail.mail_activity_data_meeting", 3,
                     "S\u00e9ance d'essai en Maths (samedi 10h)"),
    },
    {
        "name": "Fran\u00e7ais + Anglais Tronc Commun - Ali Bennis",
        "contact_name": "M. Rachid Bennis (p\u00e8re d'Ali)",
        "phone": "+212 600 000 203", "email_from": "r.bennis@exemple.ma",
        "expected_revenue": 400.0, "probability": 70, "stage": 3, "priority": "1",
        "description": "Ali est en Tronc Commun, besoin de renforcement en langues. "
                       "Devis envoy\u00e9 : Fran\u00e7ais + Anglais, 400 DH/mois.",
        "activity": ("mail.mail_activity_data_todo", 2,
                     "Relancer le p\u00e8re sur le devis envoy\u00e9"),
    },
    {
        "name": "Ajout cours de SVT 2Bac - Hiba Chraibi",
        "partner": "Hiba Chraibi",
        "expected_revenue": 300.0, "probability": 40, "stage": 1, "priority": "1",
        "description": "\u00c9l\u00e8ve d\u00e9j\u00e0 inscrite, souhaite ajouter la SVT.",
        "activity": ("mail.mail_activity_data_call", 5,
                     "Appeler Hiba pour v\u00e9rifier la place dans le cr\u00e9neau SVT"),
    },
]

for o in OPPS:
    o = dict(o)
    stage_seq = o.pop("stage")
    act_xmlid, act_days, act_summary = o.pop("activity")
    partner_name = o.pop("partner", None)
    vals = dict(o, type="opportunity", stage_id=STAGE[stage_seq].id,
                user_id=salma.id, team_id=team.id)
    if partner_name:
        vals["partner_id"] = env["res.partner"].search([("name", "=", partner_name)], limit=1).id
    lead = Lead.search([("name", "=", o["name"])], limit=1)
    if lead:
        lead.write(vals)
        action = "mis a jour"
    else:
        lead = Lead.create(vals)
        action = "cree"
    # Prochaine action (activite planifiee) - une seule activite ouverte par opportunite
    lead.activity_ids.unlink()
    lead.activity_schedule(act_xmlid, date_deadline=today + timedelta(days=act_days),
                           summary=act_summary, user_id=salma.id)
    print("[OK] Opportunite: %-58s %-16s %s" % (lead.name, lead.stage_id.name, action))

env.cr.commit()
print("Termine : 4 etapes, %d opportunites." % len(OPPS))
