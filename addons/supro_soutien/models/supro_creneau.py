from odoo import api, fields, models
from odoo.exceptions import UserError, ValidationError

JOURS = [
    ("0", "Lundi"),
    ("1", "Mardi"),
    ("2", "Mercredi"),
    ("3", "Jeudi"),
    ("4", "Vendredi"),
    ("5", "Samedi"),
    ("6", "Dimanche"),
]
JOURS_COURTS = {"0": "Lun", "1": "Mar", "2": "Mer", "3": "Jeu", "4": "Ven", "5": "Sam", "6": "Dim"}

NIVEAUX = [("tc", "Tronc Commun"), ("1bac", "1ère Bac"), ("2bac", "2ème Bac")]
# Nom des valeurs de l'attribut produit "Niveau" -> code du niveau
NIVEAU_PAR_ATTRIBUT = {"Tronc Commun": "tc", "1ère Bac": "1bac", "2ème Bac": "2bac"}
NIVEAU_COURT = {"tc": "TC", "1bac": "1Bac", "2bac": "2Bac"}


def recherche_positive(operator, value):
    """Interprete une recherche sur un champ booleen calcule.
    Odoo 19 transforme ('champ', '=', True) en ('champ', 'in', [True]) avant d'appeler la methode
    de recherche : on gere donc '=', '!=', 'in' et 'not in'."""
    if operator in ("=", "!="):
        res = bool(value)
        return res if operator == "=" else not res
    if operator in ("in", "not in"):
        res = True in {bool(v) for v in value}
        return res if operator == "in" else not res
    raise ValueError("Operateur non supporte : %s" % operator)


def _heure(h):
    return "%02d:%02d" % (int(h), round((h % 1) * 60))


class SuproCreneau(models.Model):
    _name = "supro.creneau"
    _description = "Créneau de cours"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "jour, heure_debut"

    name = fields.Char(string="Créneau", compute="_compute_name", store=True)
    product_id = fields.Many2one(
        "product.product", string="Cours (matière et niveau)", required=True, tracking=True,
        domain="[('categ_id.name', '=', 'Cours')]",
        help="Variante du produit cours : elle fixe la matière, le niveau et le tarif mensuel.",
    )
    matiere_cours = fields.Char(string="Matière", compute="_compute_matiere", store=True, translate=False)
    niveau = fields.Selection(NIVEAUX, string="Niveau", compute="_compute_niveau", store=True)
    tarif_mensuel = fields.Float(related="product_id.lst_price", string="Tarif mensuel (DH)")
    professeur_id = fields.Many2one(
        "hr.employee", string="Professeur", required=True, tracking=True,
        domain="[('job_title', 'ilike', 'professeur')]",
    )
    jour = fields.Selection(JOURS, string="Jour", required=True, default="5", tracking=True)
    heure_debut = fields.Float(string="Début", required=True, default=17.0)
    heure_fin = fields.Float(string="Fin", required=True, default=19.0)
    salle = fields.Char(string="Salle")
    capacite = fields.Integer(string="Capacité", required=True, default=12, tracking=True)
    state = fields.Selection(
        [("brouillon", "Brouillon"), ("ouvert", "Ouvert aux inscriptions"), ("ferme", "Fermé")],
        string="État", default="brouillon", required=True, tracking=True,
    )
    inscription_ids = fields.One2many("supro.inscription", "creneau_id", string="Inscriptions")
    nb_inscrits = fields.Integer(string="Inscrits", compute="_compute_remplissage", store=True)
    places_restantes = fields.Integer(string="Places restantes", compute="_compute_remplissage", store=True)
    taux_remplissage = fields.Float(string="Remplissage (%)", compute="_compute_remplissage", store=True,
                                    aggregator="avg")
    est_complet = fields.Boolean(string="Complet", compute="_compute_remplissage", store=True)

    # ------------------------------------------------------------------ calculs
    @api.depends("product_id", "jour", "heure_debut", "heure_fin", "professeur_id")
    def _compute_name(self):
        for c in self:
            if not c.product_id:
                c.name = "Nouveau créneau"
                continue
            c.name = "%s %s - %s %s-%s - %s" % (
                c.matiere_cours or "", NIVEAU_COURT.get(c.niveau, ""),
                JOURS_COURTS.get(c.jour, ""), _heure(c.heure_debut), _heure(c.heure_fin),
                c.professeur_id.name or "",
            )

    @api.depends("product_id")
    def _compute_matiere(self):
        for c in self:
            c.matiere_cours = c.product_id.product_tmpl_id.with_context(lang="fr_FR").name or False

    @api.depends("product_id")
    def _compute_niveau(self):
        for c in self:
            noms = c.product_id.product_template_attribute_value_ids.product_attribute_value_id.mapped("name")
            c.niveau = next((NIVEAU_PAR_ATTRIBUT[n] for n in noms if n in NIVEAU_PAR_ATTRIBUT), False)

    @api.depends("capacite", "inscription_ids.state")
    def _compute_remplissage(self):
        for c in self:
            n = len(c.inscription_ids.filtered(lambda i: i.state in ("active", "suspendue")))
            c.nb_inscrits = n
            c.places_restantes = max(c.capacite - n, 0)
            c.taux_remplissage = (100.0 * n / c.capacite) if c.capacite else 0.0
            c.est_complet = c.capacite > 0 and n >= c.capacite

    # ------------------------------------------------------------ regles metier
    @api.constrains("heure_debut", "heure_fin")
    def _check_horaires(self):
        for c in self:
            if not (0 <= c.heure_debut < 24 and 0 < c.heure_fin <= 24):
                raise ValidationError("Les heures doivent être comprises entre 00:00 et 24:00.")
            if c.heure_fin <= c.heure_debut:
                raise ValidationError("L'heure de fin doit être postérieure à l'heure de début.")

    @api.constrains("capacite")
    def _check_capacite(self):
        for c in self:
            if c.capacite <= 0:
                raise ValidationError("La capacité d'un créneau doit être supérieure à 0.")

    @api.constrains("professeur_id", "jour", "heure_debut", "heure_fin", "state")
    def _check_chevauchement_professeur(self):
        for c in self:
            if c.state == "ferme":
                continue
            conflit = self.search([
                ("id", "!=", c.id),
                ("professeur_id", "=", c.professeur_id.id),
                ("jour", "=", c.jour),
                ("state", "!=", "ferme"),
                ("heure_debut", "<", c.heure_fin),
                ("heure_fin", ">", c.heure_debut),
            ], limit=1)
            if conflit:
                raise ValidationError(
                    "%s a déjà un cours sur ce créneau horaire : %s." % (c.professeur_id.name, conflit.name))

    # ----------------------------------------------------------------- actions
    def action_ouvrir(self):
        self.write({"state": "ouvert"})

    def action_fermer(self):
        self.write({"state": "ferme"})

    def action_brouillon(self):
        self.write({"state": "brouillon"})

    def action_voir_inscriptions(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": "Inscriptions - %s" % self.name,
            "res_model": "supro.inscription",
            "view_mode": "list,form",
            "domain": [("creneau_id", "=", self.id)],
            "context": {"default_creneau_id": self.id},
        }

    @api.ondelete(at_uninstall=False)
    def _unlink_si_sans_inscription(self):
        for c in self:
            if c.inscription_ids.filtered(lambda i: i.state in ("active", "suspendue")):
                raise UserError("Impossible de supprimer « %s » : des élèves y sont inscrits. Fermez-le plutôt." % c.name)
