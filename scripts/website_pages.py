# -*- coding: utf-8 -*-
# Centre Supro - Etape 5c : pages du site (Accueil, A propos, Nos cours) + menu principal
# Usage (PowerShell, dans C:\odoo-dev\odoo avec le venv actif) :
#   Get-Content C:\odoo-dev\projet-supro\scripts\website_pages.py | python odoo-bin shell -c odoo.conf -d supro --no-http
# Re-executable : les pages et menus existants sont mis a jour, pas dupliques.
# Le contenu utilise les blocs (snippets) standards d'Odoo : il reste modifiable dans l'editeur.

website = env["website"].search([], limit=1)
View = env["ir.ui.view"]
Wview = View.with_context(website_id=website.id)
Page = env["website.page"]
Menu = env["website.menu"]
LANGS = [code for code, _name in env["res.lang"].get_installed()]


def page_arch(key, body):
    return ('<t t-name="%s"><t t-call="website.layout">'
            '<div id="wrap" class="oe_structure oe_empty">%s</div>'
            '</t></t>') % (key, body)


def write_all_langs(view, arch):
    for lang in LANGS:
        Wview.with_context(lang=lang).browse(view.id).write({"arch": arch})


# ============================================================================
# CONTENU DES PAGES
# ============================================================================

HOME = """
<section class="s_banner o_cc o_cc4 pt112 pb112" data-snippet="s_banner" data-name="Banni\u00e8re">
  <div class="container">
    <div class="row">
      <div class="col-lg-8 offset-lg-2 text-center">
        <h1 class="display-4"><b>R\u00e9ussissez votre Bac avec Supro</b></h1>
        <p class="lead">Cours de soutien en petits groupes pour les lyc\u00e9ens de Casablanca :
        Tronc Commun, 1\u00e8re Bac et 2\u00e8me Bac.</p>
        <p>
          <a href="/inscription" class="btn btn-lg me-2 mb-2" style="background-color:#F28C28;border-color:#F28C28;color:#FFFFFF;">Demande d'inscription</a>
          <a href="/nos-cours" class="btn btn-outline-light btn-lg mb-2">Voir nos cours et tarifs</a>
        </p>
      </div>
    </div>
  </div>
</section>

<section class="s_features pt64 pb48" data-snippet="s_features" data-name="Atouts">
  <div class="container">
    <h2 class="text-center pb32">Pourquoi choisir Supro ?</h2>
    <div class="row">
      <div class="col-lg-4 text-center pb24">
        <i class="fa fa-3x fa-users text-primary mb-3"/>
        <h4>Petits groupes</h4>
        <p>Des cr\u00e9neaux \u00e0 capacit\u00e9 limit\u00e9e pour que chaque \u00e9l\u00e8ve puisse poser ses questions et progresser.</p>
      </div>
      <div class="col-lg-4 text-center pb24">
        <i class="fa fa-3x fa-graduation-cap text-primary mb-3"/>
        <h4>Professeurs exp\u00e9riment\u00e9s</h4>
        <p>Une \u00e9quipe de professeurs sp\u00e9cialis\u00e9s par mati\u00e8re, qui connaissent les exigences de l'examen national.</p>
      </div>
      <div class="col-lg-4 text-center pb24">
        <i class="fa fa-3x fa-line-chart text-primary mb-3"/>
        <h4>Suivi r\u00e9gulier</h4>
        <p>S\u00e9ries d'exercices, r\u00e9visions et examens blancs tout au long de l'ann\u00e9e, avec un suivi des absences.</p>
      </div>
    </div>
  </div>
</section>

<section class="s_text_block o_cc o_cc2 pt64 pb48" data-snippet="s_text_block" data-name="Mati\u00e8res">
  <div class="container">
    <h2 class="text-center pb16">Nos mati\u00e8res</h2>
    <p class="text-center pb24">Toutes les mati\u00e8res sont propos\u00e9es en Tronc Commun, 1\u00e8re Bac et 2\u00e8me Bac.</p>
    <div class="row justify-content-center">
      <div class="col-6 col-md-4 col-lg-2 text-center pb24"><i class="fa fa-2x fa-calculator text-secondary mb-2"/><h5>Math\u00e9matiques</h5></div>
      <div class="col-6 col-md-4 col-lg-2 text-center pb24"><i class="fa fa-2x fa-flask text-secondary mb-2"/><h5>Physique-Chimie</h5></div>
      <div class="col-6 col-md-4 col-lg-2 text-center pb24"><i class="fa fa-2x fa-leaf text-secondary mb-2"/><h5>SVT</h5></div>
      <div class="col-6 col-md-4 col-lg-2 text-center pb24"><i class="fa fa-2x fa-book text-secondary mb-2"/><h5>Fran\u00e7ais</h5></div>
      <div class="col-6 col-md-4 col-lg-2 text-center pb24"><i class="fa fa-2x fa-globe text-secondary mb-2"/><h5>Anglais</h5></div>
    </div>
  </div>
</section>

<section class="s_text_image pt64 pb64" data-snippet="s_text_image" data-name="Guides">
  <div class="container">
    <div class="row align-items-center">
      <div class="col-lg-6 pb24">
        <h2>Guides de pr\u00e9paration 2\u00e8me Bac</h2>
        <p>Pour chaque mati\u00e8re scientifique (Math\u00e9matiques, Physique-Chimie, SVT), Supro propose un guide complet :</p>
        <ul>
          <li>un r\u00e9sum\u00e9 de tout le cours ;</li>
          <li>les sujets des examens nationaux des ann\u00e9es pr\u00e9c\u00e9dentes ;</li>
          <li>les corrections d\u00e9taill\u00e9es.</li>
        </ul>
        <p><b>50 DH le guide</b>, disponible \u00e0 l'accueil du centre.</p>
      </div>
      <div class="col-lg-6 text-center pb24">
        <i class="fa fa-5x fa-book text-primary"/>
      </div>
    </div>
  </div>
</section>

<section class="s_call_to_action o_cc o_cc4 pt48 pb48" data-snippet="s_call_to_action" data-name="Appel \u00e0 l'action">
  <div class="container">
    <div class="row align-items-center">
      <div class="col-lg-9 pb16">
        <h3><b>Les inscriptions sont ouvertes !</b></h3>
        <p class="mb-0">Laissez-nous vos coordonn\u00e9es : le secr\u00e9tariat vous rappelle pour vous proposer un cr\u00e9neau
        et une s\u00e9ance d'essai.</p>
      </div>
      <div class="col-lg-3 pb16 text-lg-end">
        <a href="/inscription" class="btn btn-lg" style="background-color:#F28C28;border-color:#F28C28;color:#FFFFFF;">Je m'inscris</a>
      </div>
    </div>
  </div>
</section>
"""

ABOUT = """
<section class="s_title o_cc o_cc4 pt64 pb48" data-snippet="s_title" data-name="Titre">
  <div class="container text-center">
    <h1><b>\u00c0 propos du Centre Supro</b></h1>
    <p class="lead">Supro, le soutien qui fait la diff\u00e9rence.</p>
  </div>
</section>

<section class="s_text_block pt64 pb32" data-snippet="s_text_block" data-name="Pr\u00e9sentation">
  <div class="container">
    <div class="row">
      <div class="col-lg-6 pb24">
        <h3>Qui sommes-nous ?</h3>
        <p>Le Centre Supro est un centre de cours de soutien situ\u00e9 dans le quartier Ma\u00e2rif, \u00e0 Casablanca.
        Il accompagne les lyc\u00e9ens du Tronc Commun \u00e0 la 2\u00e8me Bac dans les mati\u00e8res scientifiques
        (Math\u00e9matiques, Physique-Chimie, SVT) et dans les langues (Fran\u00e7ais, Anglais).</p>
        <p>Les cours ont lieu en petits groupes, en fin de journ\u00e9e en semaine et le week-end,
        pour s'adapter \u00e0 l'emploi du temps des \u00e9l\u00e8ves.</p>
      </div>
      <div class="col-lg-6 pb24">
        <h3>Notre mission</h3>
        <p>Aider chaque \u00e9l\u00e8ve \u00e0 comprendre son cours, \u00e0 prendre confiance et \u00e0 r\u00e9ussir ses examens,
        en particulier l'examen national du Baccalaur\u00e9at.</p>
        <ul>
          <li>Des explications claires et des exercices vari\u00e9s ;</li>
          <li>des s\u00e9ries de r\u00e9vision et des examens blancs ;</li>
          <li>des guides de pr\u00e9paration pour la 2\u00e8me Bac.</li>
        </ul>
      </div>
    </div>
  </div>
</section>

<section class="s_text_block o_cc o_cc2 pt64 pb48" data-snippet="s_text_block" data-name="Organisation">
  <div class="container">
    <h3 class="text-center pb24">Notre organisation</h3>
    <div class="row">
      <div class="col-md-6 col-lg-3 text-center pb24"><i class="fa fa-2x fa-building text-primary mb-2"/><h5>Direction</h5><p>Pilotage du centre, recrutement et qualit\u00e9 p\u00e9dagogique.</p></div>
      <div class="col-md-6 col-lg-3 text-center pb24"><i class="fa fa-2x fa-id-card text-primary mb-2"/><h5>Secr\u00e9tariat et Accueil</h5><p>Inscriptions, paiements mensuels, renseignements aux familles.</p></div>
      <div class="col-md-6 col-lg-3 text-center pb24"><i class="fa fa-2x fa-graduation-cap text-primary mb-2"/><h5>P\u00e9dagogie</h5><p>Cinq professeurs sp\u00e9cialis\u00e9s, un par mati\u00e8re.</p></div>
      <div class="col-md-6 col-lg-3 text-center pb24"><i class="fa fa-2x fa-truck text-primary mb-2"/><h5>Achats et Logistique</h5><p>Fournitures, guides de pr\u00e9paration, entretien des locaux.</p></div>
    </div>
  </div>
</section>

<section class="s_text_block pt64 pb48" data-snippet="s_text_block" data-name="\u00c9quipe">
  <div class="container">
    <h3 class="text-center pb24">L'\u00e9quipe p\u00e9dagogique</h3>
    <div class="row justify-content-center">
      <div class="col-6 col-md-4 col-lg-2 text-center pb24"><i class="fa fa-3x fa-user-circle text-secondary mb-2"/><h6>Mehdi Lahlou</h6><p class="small">Math\u00e9matiques</p></div>
      <div class="col-6 col-md-4 col-lg-2 text-center pb24"><i class="fa fa-3x fa-user-circle text-secondary mb-2"/><h6>Nadia Fassi</h6><p class="small">Physique-Chimie</p></div>
      <div class="col-6 col-md-4 col-lg-2 text-center pb24"><i class="fa fa-3x fa-user-circle text-secondary mb-2"/><h6>Sanaa Kettani</h6><p class="small">SVT</p></div>
      <div class="col-6 col-md-4 col-lg-2 text-center pb24"><i class="fa fa-3x fa-user-circle text-secondary mb-2"/><h6>Leila Amrani</h6><p class="small">Fran\u00e7ais</p></div>
      <div class="col-6 col-md-4 col-lg-2 text-center pb24"><i class="fa fa-3x fa-user-circle text-secondary mb-2"/><h6>Hamza Rami</h6><p class="small">Anglais</p></div>
    </div>
    <p class="text-center pt16"><a href="/contactus" class="btn btn-primary">Nous contacter</a></p>
  </div>
</section>
"""

COURSES = """
<section class="s_title o_cc o_cc4 pt64 pb48" data-snippet="s_title" data-name="Titre">
  <div class="container text-center">
    <h1><b>Nos cours et tarifs</b></h1>
    <p class="lead">Paiement mensuel, par mati\u00e8re. Aucuns frais d'inscription.</p>
  </div>
</section>

<section class="s_comparisons pt64 pb48" data-snippet="s_comparisons" data-name="Tarifs">
  <div class="container">
    <div class="row">
      <div class="col-lg-4 pb24">
        <div class="card text-center h-100">
          <div class="card-header"><h4 class="mb-0">Mati\u00e8res scientifiques</h4><small>Tronc Commun et 1\u00e8re Bac</small></div>
          <div class="card-body">
            <h2 class="text-primary"><b>200 DH</b> <small class="text-muted">/ mois</small></h2>
            <p>par mati\u00e8re</p>
            <ul class="list-unstyled">
              <li>Math\u00e9matiques, Physique-Chimie, SVT</li>
              <li>1 s\u00e9ance par semaine</li>
              <li>4 s\u00e9ances par mois</li>
            </ul>
          </div>
          <div class="card-footer"><a href="/inscription" class="btn btn-primary">S'inscrire</a></div>
        </div>
      </div>
      <div class="col-lg-4 pb24">
        <div class="card text-center h-100 border-secondary">
          <div class="card-header o_cc o_cc4"><h4 class="mb-0">Mati\u00e8res scientifiques</h4><small>2\u00e8me Bac (ann\u00e9e de l'examen national)</small></div>
          <div class="card-body">
            <h2 class="text-primary"><b>300 DH</b> <small class="text-muted">/ mois</small></h2>
            <p>par mati\u00e8re</p>
            <ul class="list-unstyled">
              <li>Math\u00e9matiques, Physique-Chimie, SVT</li>
              <li>2 s\u00e9ances par semaine</li>
              <li>8 s\u00e9ances par mois</li>
            </ul>
          </div>
          <div class="card-footer"><a href="/inscription" class="btn" style="background-color:#F28C28;border-color:#F28C28;color:#FFFFFF;">S'inscrire</a></div>
        </div>
      </div>
      <div class="col-lg-4 pb24">
        <div class="card text-center h-100">
          <div class="card-header"><h4 class="mb-0">Langues</h4><small>Tous les niveaux</small></div>
          <div class="card-body">
            <h2 class="text-primary"><b>200 DH</b> <small class="text-muted">/ mois</small></h2>
            <p>par mati\u00e8re</p>
            <ul class="list-unstyled">
              <li>Fran\u00e7ais, Anglais</li>
              <li>1 s\u00e9ance par semaine</li>
              <li>4 s\u00e9ances par mois</li>
            </ul>
          </div>
          <div class="card-footer"><a href="/inscription" class="btn btn-primary">S'inscrire</a></div>
        </div>
      </div>
    </div>
  </div>
</section>

<section class="s_text_block o_cc o_cc2 pt48 pb32" data-snippet="s_text_block" data-name="Guides">
  <div class="container">
    <div class="row align-items-center">
      <div class="col-lg-8 pb16">
        <h3>Guides de pr\u00e9paration 2\u00e8me Bac : 50 DH</h3>
        <p class="mb-0">R\u00e9sum\u00e9 du cours et examens nationaux corrig\u00e9s, en Math\u00e9matiques, Physique-Chimie et SVT.
        En vente \u00e0 l'accueil du centre.</p>
      </div>
      <div class="col-lg-4 pb16 text-lg-end"><i class="fa fa-4x fa-book text-primary"/></div>
    </div>
  </div>
</section>

<section class="s_text_block pt64 pb48" data-snippet="s_text_block" data-name="Fonctionnement">
  <div class="container">
    <h3 class="pb16">Comment \u00e7a marche ?</h3>
    <div class="row">
      <div class="col-lg-3 pb24"><h5><span class="badge bg-primary me-2">1</span>Demande</h5><p>Remplissez le formulaire d'inscription ou passez au secr\u00e9tariat.</p></div>
      <div class="col-lg-3 pb24"><h5><span class="badge bg-primary me-2">2</span>S\u00e9ance d'essai</h5><p>Votre enfant assiste \u00e0 une premi\u00e8re s\u00e9ance pour d\u00e9couvrir le groupe.</p></div>
      <div class="col-lg-3 pb24"><h5><span class="badge bg-primary me-2">3</span>Inscription</h5><p>Choix des mati\u00e8res et du cr\u00e9neau, selon les places disponibles.</p></div>
      <div class="col-lg-3 pb24"><h5><span class="badge bg-primary me-2">4</span>Paiement mensuel</h5><p>Le paiement se fait au d\u00e9but de chaque mois, au secr\u00e9tariat.</p></div>
    </div>
    <p class="text-muted small">Horaires des cours : du lundi au vendredi de 17h \u00e0 21h, samedi et dimanche de 9h \u00e0 19h.</p>
  </div>
</section>
"""

# ============================================================================
# 1. ACCUEIL (vue website.homepage, copie propre au site)
# ============================================================================
home_view = env.ref("website.homepage")
write_all_langs(home_view, page_arch("website.homepage", HOME))
print("[OK] Page       : /            Accueil")

# ============================================================================
# 2. PAGES A PROPOS ET NOS COURS
# ============================================================================
PAGES = [
    ("\u00c0 propos", "/a-propos", ABOUT, "\u00c0 propos du Centre Supro"),
    ("Nos cours", "/nos-cours", COURSES, "Nos cours et tarifs - Centre Supro"),
]
for name, url, body, title in PAGES:
    page = Page.search([("url", "=", url), ("website_id", "in", [website.id, False])], limit=1)
    if not page:
        res = website.with_context(website_id=website.id).new_page(name=name, add_menu=False)
        page = Page.search([("view_id", "=", res["view_id"])], limit=1)
        page.url = url
        action = "cree"
    else:
        action = "mis a jour"
    page.write({"is_published": True, "website_meta_title": title})
    write_all_langs(page.view_id, page_arch(page.view_id.key, body))
    print("[OK] Page       : %-12s %s (%s)" % (url, name, action))

# ============================================================================
# 3. MENU PRINCIPAL : Accueil, A propos, Nos cours, Contact
# ============================================================================
top_menu = website.menu_id
MENUS = [
    ("Accueil", "/", 10),
    ("\u00c0 propos", "/a-propos", 20),
    ("Nos cours", "/nos-cours", 30),
    ("Inscription", "/inscription", 35),
    ("Contact", "/contactus", 40),
]
for name, url, seq in MENUS:
    menu = Menu.search([("parent_id", "=", top_menu.id), ("url", "=", url)], limit=1)
    if not menu and url == "/inscription":
        continue  # cree par website_inscription.py
    if not menu:
        menu = Menu.create({"name": name, "url": url, "parent_id": top_menu.id,
                            "website_id": website.id, "sequence": seq})
        action = "cree"
    else:
        menu.sequence = seq
        action = "mis a jour"
    for lang in LANGS:
        menu.with_context(lang=lang).name = name
    print("[OK] Menu       : %-12s %s (%s)" % (name, url, action))

env.cr.commit()

# Prevenir le serveur Odoo de vider son cache
try:
    env.registry.clear_all_caches()
    env.registry.signal_changes()
    print("[OK] Cache      : le serveur rechargera les pages (sinon : redemarrer Odoo)")
except Exception as exc:
    print("[!!] Cache      : redemarrer le serveur Odoo (%s)" % exc)

print("Termine : 3 pages, %d entrees de menu." % len(MENUS))