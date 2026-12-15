# -*- coding: utf-8 -*-
# Centre Supro - Etape 5d : page /inscription avec formulaire relie au CRM
# Usage (PowerShell, dans C:\odoo-dev\odoo avec le venv actif) :
#   Get-Content C:\odoo-dev\projet-supro\scripts\website_inscription.py | python odoo-bin shell -c odoo.conf -d supro --no-http
# Re-executable.
# Chaque demande envoyee cree une opportunite CRM (equipe Inscriptions, Salma, etape "Demande recue").
# Les champs non standard (eleve, niveau, matieres) sont ajoutes automatiquement dans la description.

website = env["website"].search([], limit=1)
View = env["ir.ui.view"]
Wview = View.with_context(website_id=website.id)
Page = env["website.page"]
Menu = env["website.menu"]
LANGS = [code for code, _name in env["res.lang"].get_installed()]

# --- 0. Verification : le module website_crm doit etre installe ------------------
mod = env["ir.module.module"].search([("name", "=", "website_crm")], limit=1)
if mod.state != "installed":
    raise Exception("Le module website_crm (Formulaire de contact -> CRM) n'est pas installe. "
                    "Installez-le depuis Applications (retirer le filtre Applications, chercher website_crm).")
print("[OK] Module     : website_crm installe")

# --- 1. Affectation automatique des demandes du site ----------------------------
team = env.ref("sales_team.team_sales_department")
salma = env["res.users"].search([("login", "=", "secretariat@supro.ma")], limit=1)
website.write({"crm_default_team_id": team.id, "crm_default_user_id": salma.id})
print("[OK] Site       : demandes -> equipe %s, vendeuse %s" % (team.name, salma.name))

# --- 2. Contenu de la page ---------------------------------------------------------


def field(name, label, ftype="text", required=True, col="col-lg-6", custom=False):
    req_cls = " s_website_form_required" if required and custom else (" s_website_form_model_required" if required else "")
    cus_cls = " s_website_form_custom" if custom else ""
    mark = '<span class="s_website_form_mark"> *</span>' if required else ""
    req = ' required="1"' if required else ""
    fid = "sup_" + "".join(c for c in name.lower() if c.isalnum())
    if ftype == "textarea":
        inp = '<textarea id="%s" class="form-control s_website_form_input" name="%s" rows="4"%s></textarea>' % (fid, name, req)
        dtype = "text"
    else:
        inp = '<input id="%s" type="%s" class="form-control s_website_form_input" name="%s"%s/>' % (fid, ftype, name, req)
        dtype = "char"
    return ('<div data-name="Field" class="s_website_form_field mb-3 %s%s%s" data-type="%s">'
            '<label class="s_website_form_label" for="%s"><span class="s_website_form_label_content">%s</span>%s</label>'
            '%s</div>') % (col, cus_cls, req_cls, dtype, fid, label, mark, inp)


def select_field(name, label, options):
    opts = '<option value="">-- Choisir --</option>' + "".join(
        '<option value="%s">%s</option>' % (o, o) for o in options)
    return ('<div data-name="Field" class="s_website_form_field mb-3 col-lg-6 s_website_form_custom s_website_form_required" data-type="selection">'
            '<label class="s_website_form_label" for="sup_niveau"><span class="s_website_form_label_content">%s</span>'
            '<span class="s_website_form_mark"> *</span></label>'
            '<select id="sup_niveau" class="form-select s_website_form_input" name="%s" required="1">%s</select></div>') % (label, name, opts)


def checkboxes(name, label, options):
    boxes = "".join(
        '<div class="checkbox form-check form-check-inline">'
        '<input type="checkbox" class="s_website_form_input form-check-input" id="sup_mat_%d" name="%s" value="%s"/>'
        '<label class="form-check-label s_website_form_check_label" for="sup_mat_%d">%s</label></div>' % (i, name, o, i, o)
        for i, o in enumerate(options))
    return ('<div data-name="Field" class="s_website_form_field mb-3 col-12 s_website_form_custom" data-type="many2many">'
            '<label class="s_website_form_label"><span class="s_website_form_label_content">%s</span></label>'
            '<div class="s_website_form_multiple" data-name="%s" data-display="horizontal">%s</div></div>') % (label, name, boxes)


FORM_FIELDS = "".join([
    field("contact_name", "Nom du parent (ou de l'\u00e9l\u00e8ve majeur)"),
    field("Nom de l'\u00e9l\u00e8ve", "Nom de l'\u00e9l\u00e8ve", custom=True),
    field("phone", "T\u00e9l\u00e9phone", ftype="tel"),
    field("email_from", "E-mail", ftype="email"),
    select_field("Niveau", "Niveau", ["Tronc Commun", "1\u00e8re Bac", "2\u00e8me Bac"]),
    field("partner_name", "Lyc\u00e9e fr\u00e9quent\u00e9", required=False),
    checkboxes("Mati\u00e8res souhait\u00e9es", "Mati\u00e8res souhait\u00e9es",
               ["Math\u00e9matiques", "Physique-Chimie", "SVT", "Fran\u00e7ais", "Anglais"]),
    field("description", "Message (disponibilit\u00e9s, questions...)", ftype="textarea", required=False, col="col-12"),
    # Titre de l'opportunite CRM (champ cache)
    '<div data-name="Field" class="s_website_form_field mb-3 col-12 s_website_form_dnone" data-type="char">'
    '<input type="hidden" class="form-control s_website_form_input" name="name" value="Demande d\'inscription (site web)"/></div>',
    '<div data-name="Submit Button" class="mb-0 py-2 col-12 s_website_form_submit s_website_form_no_submit_label">'
    '<a href="#" role="button" class="btn btn-lg s_website_form_send" '
    'style="background-color:#F28C28;border-color:#F28C28;color:#FFFFFF;">Envoyer ma demande</a>'
    '<span id="s_website_form_result"></span></div>',
])

BODY = """
<section class="s_title o_cc o_cc4 pt64 pb48" data-snippet="s_title" data-name="Titre">
  <div class="container text-center">
    <h1><b>Demande d'inscription</b></h1>
    <p class="lead">Remplissez ce formulaire : le secr\u00e9tariat vous rappelle sous 24 h pour vous proposer
    un cr\u00e9neau et une s\u00e9ance d'essai gratuite.</p>
  </div>
</section>
<section class="s_website_form pt48 pb48" data-vcss="001" data-snippet="s_website_form" data-name="Formulaire">
  <div class="container">
    <div class="row">
      <div class="col-lg-8 pb24">
        <form id="supro_inscription_form" action="/website/form/" method="post" enctype="multipart/form-data"
              class="o_mark_required" data-mark="*" data-model_name="crm.lead"
              data-success-mode="redirect" data-success-page="/contactus-thank-you" data-pre-fill="true">
          <div class="s_website_form_rows row s_col_no_bgcolor">%s</div>
        </form>
      </div>
      <div class="col-lg-4 pb24">
        <div class="card o_cc o_cc2">
          <div class="card-body">
            <h5>Centre Supro</h5>
            <p class="mb-2"><i class="fa fa-map-marker fa-fw me-2"/>25, Rue Ibnou Mounir, Ma\u00e2rif, Casablanca</p>
            <p class="mb-2"><i class="fa fa-phone fa-fw me-2"/>+212 522 00 00 00</p>
            <p class="mb-2"><i class="fa fa-envelope fa-fw me-2"/>contact@supro.ma</p>
            <p class="mb-0"><i class="fa fa-clock-o fa-fw me-2"/>Lun-Ven : 17h-21h<br/>Sam-Dim : 9h-19h</p>
          </div>
        </div>
        <p class="small text-muted pt16">Tarifs : 200 DH/mois par mati\u00e8re (300 DH en 2\u00e8me Bac pour les mati\u00e8res
        scientifiques). Voir <a href="/nos-cours">nos cours et tarifs</a>.</p>
      </div>
    </div>
  </div>
</section>
""" % FORM_FIELDS

# --- 3. Creation / mise a jour de la page /inscription -----------------------------
url = "/inscription"
page = Page.search([("url", "=", url), ("website_id", "in", [website.id, False])], limit=1)
if not page:
    res = website.with_context(website_id=website.id).new_page(name="Inscription", add_menu=False)
    page = Page.search([("view_id", "=", res["view_id"])], limit=1)
    page.url = url
    action = "cree"
else:
    action = "mis a jour"
page.write({"is_published": True, "website_meta_title": "Demande d'inscription - Centre Supro"})
arch = ('<t t-name="%s"><t t-call="website.layout">'
        '<div id="wrap" class="oe_structure oe_empty">%s</div></t></t>') % (page.view_id.key, BODY)
for lang in LANGS:
    Wview.with_context(lang=lang).browse(page.view_id.id).write({"arch": arch})
print("[OK] Page       : %s (%s)" % (url, action))

# --- 4. Menu : Accueil, A propos, Nos cours, Inscription, Contact --------------------
top_menu = website.menu_id
menu = Menu.search([("parent_id", "=", top_menu.id), ("url", "=", url)], limit=1)
if not menu:
    menu = Menu.create({"name": "Inscription", "url": url, "parent_id": top_menu.id,
                        "website_id": website.id, "sequence": 35})
contact_menu = Menu.search([("parent_id", "=", top_menu.id), ("url", "=", "/contactus")], limit=1)
if contact_menu:
    contact_menu.sequence = 40
for lang in LANGS:
    menu.with_context(lang=lang).name = "Inscription"
print("[OK] Menu       : Inscription -> %s" % url)

# --- 5. Les boutons d'inscription du site pointent vers /inscription ----------------
LINK_PAIRS = [
    ('href="/contactus" class="btn btn-lg', 'href="/inscription" class="btn btn-lg'),
    ('href="/contactus" class="btn"', 'href="/inscription" class="btn"'),
    ('href="/contactus" class="btn btn-primary">S', 'href="/inscription" class="btn btn-primary">S'),
    ('<a href="/contactus">Demande d', '<a href="/inscription">Demande d'),
]
CTA_PAIRS = [
    ('href="/contactus"', 'href="/inscription"'),
    ("Contact Us", "Demande d'inscription"),
    ("Contactez-nous", "Demande d'inscription"),
]


def patch_views(views, pairs):
    n = 0
    for v in views:
        if v.website_id and v.website_id != website:
            continue
        if not v.website_id and View.search_count([("key", "=", v.key), ("website_id", "=", website.id)]):
            continue
        for lang in LANGS:
            old = v.with_context(lang=lang).arch
            new = old
            for a, b in pairs:
                new = new.replace(a, b)
            if new != old:
                Wview.with_context(lang=lang).browse(v.id).write({"arch": new})
                n += 1
    return n


keys = ["website.homepage", "website.footer_custom"]
keys += env["website.page"].search([("url", "=", "/nos-cours")]).view_id.mapped("key")
targets = View.search([("key", "in", keys), ("website_id", "in", [website.id, False])])
print("[OK] Liens      : %d vue(s) mises a jour vers /inscription" % patch_views(targets, LINK_PAIRS))

cta = View.search([("key", "=", "website.header_call_to_action"), ("website_id", "in", [website.id, False])])
if cta:
    print("[OK] En-tete    : bouton -> 'Demande d'inscription' (%d maj)" % patch_views(cta, CTA_PAIRS))
else:
    print("[!!] En-tete    : vue header_call_to_action introuvable (bouton a modifier dans l'editeur)")

env.cr.commit()
try:
    env.registry.clear_all_caches()
    env.registry.signal_changes()
    print("[OK] Cache      : le serveur rechargera les pages (sinon : redemarrer Odoo)")
except Exception as exc:
    print("[!!] Cache      : redemarrer le serveur Odoo (%s)" % exc)
print("Termine : page /inscription prete.")
