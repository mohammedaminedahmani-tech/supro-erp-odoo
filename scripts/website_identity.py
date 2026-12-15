# -*- coding: utf-8 -*-
# Centre Supro - Etape 5a : identite du site web (nom, logo, reseaux, en-tete, pied de page)
# Usage (PowerShell, dans C:\odoo-dev\odoo avec le venv actif) :
#   Get-Content C:\odoo-dev\projet-supro\scripts\website_identity.py | python odoo-bin shell -c odoo.conf -d supro --no-http
# Re-executable. Les vues modifiees sont des copies propres au site (mecanisme COW d'Odoo) :
# les vues d'origine du module website restent intactes.

website = env["website"].search([], limit=1)
company = env.company
View = env["ir.ui.view"]

# --- 1. Nom, logo, reseaux sociaux ---------------------------------------------
website.write({
    "name": "Centre Supro",
    "logo": company.logo,
    "social_facebook": "https://www.facebook.com/centresupro",
    "social_instagram": "https://www.instagram.com/centresupro",
    "social_twitter": False,
    "social_linkedin": False,
    "social_github": False,
    "social_youtube": False,
})
print("[OK] Site       : nom = %s, logo = logo de la societe" % website.name)

# --- 2. Remplacement des textes fictifs d'Odoo, dans TOUTES les langues -----------
# Les vues QWeb sont traduisibles : chaque langue (en_US, fr_FR) a sa propre copie du texte.
# On corrige donc chaque langue installee.
LANGS = [code for code, _name in env["res.lang"].get_installed()]
Wview = View.with_context(website_id=website.id)

COORDONNEES = [
    ("+1 555-555-5556", "+212 522 00 00 00"),
    ("+1 (650) 555-0111", "+212 522 00 00 00"),
    ("info@yourcompany.example.com", "contact@supro.ma"),
]
COPYRIGHT = [
    ("Company name", "Centre Supro"),
    ("Company Name", "Centre Supro"),
    ("Your Company", "Centre Supro"),
    ("Nom de l'entreprise", "Centre Supro"),
    ("Nom de l\u2019entreprise", "Centre Supro"),
]


def views_containing(texts, key_like=None):
    """Ids des vues QWeb dont le texte (toutes langues confondues) contient un des textes."""
    clauses = " OR ".join(["arch_db::text ILIKE %s"] * len(texts))
    params = ["%%%s%%" % t for t in texts]
    sql = "SELECT id FROM ir_ui_view WHERE type = 'qweb' AND (%s)" % clauses
    if key_like:
        sql += " AND key ILIKE %s"
        params.append("%%%s%%" % key_like)
    env.cr.execute(sql, params)
    return View.browse([r[0] for r in env.cr.fetchall()])


def replace_everywhere(pairs, key_like=None):
    count = 0
    for v in views_containing([old for old, _ in pairs], key_like):
        if v.website_id and v.website_id != website:
            continue  # vue d'un autre site
        if not v.website_id and View.search_count([("key", "=", v.key), ("website_id", "=", website.id)]):
            continue  # une copie propre au site existe deja : c'est elle qu'on corrige
        for lang in LANGS:
            arch = v.with_context(lang=lang).arch
            new = arch
            for old, rep in pairs:
                new = new.replace(old, rep)
            if new != arch:
                Wview.with_context(lang=lang).browse(v.id).write({"arch": new})
                count += 1
                print("[OK] Vue        : %-40s (%s)" % (v.key, lang))
    return count


n = replace_everywhere(COORDONNEES)
print("[OK] Coordonnees: %d correction(s)" % n)

# Pages Contact et Remerciement : nom et adresse fictifs d'Odoo
CONTACT_PAGES = [
    ("3575 Fake Buena Vista Avenue", "25, Rue Ibnou Mounir, Ma\u00e2rif, Casablanca"),
    ("My Company", "Centre Supro"),
    ("Ma soci\u00e9t\u00e9", "Centre Supro"),
]
n = replace_everywhere(CONTACT_PAGES, key_like="contactus")
print("[OK] Contact    : %d correction(s) (pages Contact et Merci)" % n)

# --- 3. Copyright (uniquement dans les vues de copyright) -------------------------
n = replace_everywhere(COPYRIGHT, key_like="copyright")
print("[OK] Copyright  : %d correction(s)" % n)

# --- 4. Pied de page personnalise -----------------------------------------------
FOOTER = """<data>
<xpath expr="//div[@id='footer']" position="replace">
<div id="footer" class="oe_structure oe_structure_solo" t-ignore="true" t-if="not no_footer">
  <section class="s_text_block pt48 pb24" data-snippet="s_text_block" data-name="Texte">
    <div class="container">
      <div class="row">
        <div class="col-lg-3 pb24">
          <h5>Liens utiles</h5>
          <ul class="list-unstyled">
            <li><a href="/">Accueil</a></li>
            <li><a href="/a-propos">\u00c0 propos</a></li>
            <li><a href="/nos-cours">Nos cours</a></li>
            <li><a href="/inscription">Demande d'inscription</a></li>
          </ul>
        </div>
        <div class="col-lg-5 pb24">
          <h5>Centre Supro</h5>
          <p>Centre de cours de soutien pour lyc\u00e9ens \u00e0 Casablanca : Tronc Commun, 1\u00e8re Bac et 2\u00e8me Bac.
          Math\u00e9matiques, Physique-Chimie, SVT, Fran\u00e7ais et Anglais, en petits groupes, avec des professeurs exp\u00e9riment\u00e9s.</p>
          <p><b>Supro, le soutien qui fait la diff\u00e9rence.</b></p>
        </div>
        <div class="col-lg-4 pb24">
          <h5>Nous trouver</h5>
          <ul class="list-unstyled">
            <li><i class="fa fa-map-marker fa-fw me-2"/>25, Rue Ibnou Mounir, Ma\u00e2rif, Casablanca</li>
            <li><i class="fa fa-phone fa-fw me-2"/><a href="tel:+212522000000">+212 522 00 00 00</a></li>
            <li><i class="fa fa-envelope fa-fw me-2"/><a href="mailto:contact@supro.ma">contact@supro.ma</a></li>
            <li><i class="fa fa-clock-o fa-fw me-2"/>Lun-Ven : 17h-21h / Sam-Dim : 9h-19h</li>
          </ul>
        </div>
      </div>
    </div>
  </section>
</div>
</xpath>
</data>"""

footer_view = env.ref("website.footer_custom", raise_if_not_found=False)
if footer_view:
    for lang in LANGS:
        Wview.with_context(lang=lang).browse(footer_view.id).write({"arch": FOOTER})
    print("[OK] Pied de page : contenu Centre Supro (%s)" % ", ".join(LANGS))
else:
    print("[!!] Pied de page : vue website.footer_custom introuvable")

env.cr.commit()

# --- 5. Prevenir le serveur Odoo en cours d'execution de vider son cache --------------
try:
    env.registry.clear_all_caches()
    env.registry.signal_changes()
    print("[OK] Cache      : le serveur rechargera les pages (sinon : redemarrer Odoo)")
except Exception as exc:
    print("[!!] Cache      : redemarrer le serveur Odoo pour voir les changements (%s)" % exc)

print("Termine : identite du site mise a jour.")