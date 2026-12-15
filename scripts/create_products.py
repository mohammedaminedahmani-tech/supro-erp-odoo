# -*- coding: utf-8 -*-
# Centre Supro - Etape 4c : categories, attribut "Niveau", produits et services
# Usage (PowerShell, dans C:\odoo-dev\odoo avec le venv actif) :
#   Get-Content C:\odoo-dev\projet-supro\scripts\create_products.py | python odoo-bin shell -c odoo.conf -d supro --no-http
# Re-executable : les enregistrements existants sont mis a jour, pas dupliques.
# Les accents sont ecrits en \uXXXX pour survivre au pipe PowerShell.

env = env(context=dict(env.context, lang="fr_FR"))
Category = env["product.category"]
Attribute = env["product.attribute"]
Template = env["product.template"]
Partner = env["res.partner"]


def supplier(name):
    p = Partner.search([("name", "=", name)], limit=1)
    if not p:
        raise Exception("Fournisseur introuvable : %s (lancer create_contacts.py d'abord)" % name)
    return p


def get_or_create(model, domain, vals):
    rec = model.search(domain, limit=1)
    if rec:
        rec.write(vals)
        return rec, "mis a jour"
    return model.create(vals), "cree"


# --- Categories ---------------------------------------------------------------
# Odoo 19 n'a plus de categorie racine "All" par defaut : categories de premier niveau
CATEG = {}
for key, name in [("cours", "Cours"), ("guides", "Guides de pr\u00e9paration"),
                  ("fournitures", "Fournitures"), ("charges", "Charges")]:
    c, a = get_or_create(Category, [("name", "=", name)], {"name": name})
    CATEG[key] = c
    print("[OK] Categorie  : %-40s %s" % (c.complete_name, a))

# --- Attribut Niveau (variantes) ------------------------------------------------
niveau, a = get_or_create(Attribute, [("name", "=", "Niveau")],
                          {"name": "Niveau", "create_variant": "always", "display_type": "radio"})
print("[OK] Attribut   : Niveau %s" % a)
NIVEAUX = ["Tronc Commun", "1\u00e8re Bac", "2\u00e8me Bac"]
VAL = {}
for seq, n in enumerate(NIVEAUX):
    v = niveau.value_ids.filtered(lambda x: x.name == n)
    if not v:
        v = env["product.attribute.value"].create({"name": n, "attribute_id": niveau.id, "sequence": seq})
    VAL[n] = v

# --- 1. Cours (services vendus, variantes par niveau) -----------------------------
# Matieres scientifiques : 200 DH (TC, 1Bac, 4 seances/mois), 300 DH en 2Bac (8 seances/mois)
# Langues : 200 DH pour tous les niveaux (4 seances/mois)
# Pas de TVA sur les cours (choix de simplification : enseignement prive exonere).
COURS = [
    ("Cours de Math\u00e9matiques", "C-MATH", 100),
    ("Cours de Physique-Chimie",    "C-PC",   100),
    ("Cours de SVT",                "C-SVT",  100),
    ("Cours de Fran\u00e7ais",      "C-FR",   0),
    ("Cours d'Anglais",             "C-ANG",  0),
]
for name, code, extra_2bac in COURS:
    vals = {
        "name": name, "type": "service", "categ_id": CATEG["cours"].id,
        "list_price": 200.0, "sale_ok": True, "purchase_ok": False,
        "invoice_policy": "order", "taxes_id": [(5, 0, 0)],
        "description_sale": "Abonnement mensuel - %s" % name,
    }
    tmpl, a = get_or_create(Template, [("name", "=", name)], vals)
    if not tmpl.attribute_line_ids:
        tmpl.write({"attribute_line_ids": [(0, 0, {
            "attribute_id": niveau.id,
            "value_ids": [(6, 0, [VAL[n].id for n in NIVEAUX])],
        })]})
    # Supplement de prix pour le 2eme Bac
    for ptav in tmpl.attribute_line_ids.product_template_value_ids:
        ptav.price_extra = extra_2bac if ptav.product_attribute_value_id == VAL["2\u00e8me Bac"] else 0.0
    # Reference interne par variante : C-MATH-TC, C-MATH-1BAC, C-MATH-2BAC
    suffix = {"Tronc Commun": "TC", "1\u00e8re Bac": "1BAC", "2\u00e8me Bac": "2BAC"}
    for variant in tmpl.product_variant_ids:
        lvl = variant.product_template_attribute_value_ids.product_attribute_value_id.name
        variant.default_code = "%s-%s" % (code, suffix.get(lvl, "X"))
    print("[OK] Cours      : %-40s %s (%d variantes)" % (name, a, len(tmpl.product_variant_ids)))

# --- 2. Guides (produits stockes, achetes a l'imprimerie et revendus) -------------
imprimerie = supplier("Imprimerie Al Maarif Print")
GUIDES = [
    ("Guide de pr\u00e9paration Maths 2Bac",          "G-MATH-2BAC"),
    ("Guide de pr\u00e9paration Physique-Chimie 2Bac", "G-PC-2BAC"),
    ("Guide de pr\u00e9paration SVT 2Bac",            "G-SVT-2BAC"),
]
for name, code in GUIDES:
    vals = {
        "name": name, "default_code": code, "type": "consu", "is_storable": True,
        "categ_id": CATEG["guides"].id, "list_price": 50.0, "standard_price": 30.0,
        "sale_ok": True, "purchase_ok": True, "invoice_policy": "order",
        "taxes_id": [(5, 0, 0)],
        "description_sale": "R\u00e9sum\u00e9 de cours + examens nationaux corrig\u00e9s",
    }
    tmpl, a = get_or_create(Template, [("default_code", "=", code)], vals)
    if not tmpl.seller_ids.filtered(lambda s: s.partner_id == imprimerie):
        tmpl.write({"seller_ids": [(0, 0, {"partner_id": imprimerie.id, "price": 30.0, "min_qty": 1})]})
    print("[OK] Guide      : %-40s %s" % (name, a))

# --- 3. Fournitures (produits stockes, achetes, non vendus) -----------------------
FOURNITURES = [
    ("Marqueur tableau blanc",        "F-MARQ",  8.0,   "Papeterie Casa Bureau"),
    ("Ramette papier A4 (500 f.)",    "F-A4",    45.0,  "Papeterie Casa Bureau"),
    ("Cartouche d'encre imprimante",  "F-ENCRE", 250.0, "InfoTech Maroc"),
]
for name, code, cost, supp_name in FOURNITURES:
    supp = supplier(supp_name)
    vals = {
        "name": name, "default_code": code, "type": "consu", "is_storable": True,
        "categ_id": CATEG["fournitures"].id, "standard_price": cost, "list_price": 0.0,
        "sale_ok": False, "purchase_ok": True, "taxes_id": [(5, 0, 0)],
    }
    tmpl, a = get_or_create(Template, [("default_code", "=", code)], vals)
    if not tmpl.seller_ids.filtered(lambda s: s.partner_id == supp):
        tmpl.write({"seller_ids": [(0, 0, {"partner_id": supp.id, "price": cost, "min_qty": 1})]})
    print("[OK] Fourniture : %-40s %s" % (name, a))

# --- 4. Charges (services achetes : loyer, menage) ---------------------------------
CHARGES = [
    ("Loyer mensuel du local (eau et \u00e9lectricit\u00e9 incluses)", "CH-LOYER", 6000.0, "Karim Benjelloun"),
    ("M\u00e9nage mensuel des locaux",  "CH-MENAGE", 1500.0, "Net Pro Services"),
]
for name, code, cost, supp_name in CHARGES:
    supp = supplier(supp_name)
    vals = {
        "name": name, "default_code": code, "type": "service",
        "categ_id": CATEG["charges"].id, "standard_price": cost, "list_price": 0.0,
        "sale_ok": False, "purchase_ok": True, "purchase_method": "purchase",
        "taxes_id": [(5, 0, 0)],
    }
    tmpl, a = get_or_create(Template, [("default_code", "=", code)], vals)
    if not tmpl.seller_ids.filtered(lambda s: s.partner_id == supp):
        tmpl.write({"seller_ids": [(0, 0, {"partner_id": supp.id, "price": cost, "min_qty": 1})]})
    print("[OK] Charge     : %-40s %s" % (tmpl.name, a))

env.cr.commit()
print("Termine : %d cours (x3 niveaux), %d guides, %d fournitures, %d charges."
      % (len(COURS), len(GUIDES), len(FOURNITURES), len(CHARGES)))