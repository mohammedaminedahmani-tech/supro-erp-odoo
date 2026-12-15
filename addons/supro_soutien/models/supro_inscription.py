from dateutil.relativedelta import relativedelta

from odoo import api, fields, models
from odoo.exceptions import UserError, ValidationError

from .supro_creneau import NIVEAUX, recherche_positive


def _fin_annee_scolaire(today):
    """30 juin de l'année scolaire en cours (septembre -> juin)."""
    annee = today.year + 1 if today.month >= 7 else today.year
    return today.replace(year=annee, month=6, day=30)


class SuproInscription(models.Model):
    _name = "supro.inscription"
    _description = "Inscription d'un élève à un créneau"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "date_debut desc, id desc"

    name = fields.Char(string="Référence", readonly=True, copy=False, default="Nouvelle")
    eleve_id = fields.Many2one(
        "res.partner", string="Élève", required=True, tracking=True, index=True,
        domain="[('est_eleve', '=', True)]",
    )
    niveau_eleve = fields.Selection(related="eleve_id.niveau_scolaire", string="Niveau de l'élève")
    nom_parent = fields.Char(related="eleve_id.nom_parent", string="Parent")
    telephone_parent = fields.Char(related="eleve_id.telephone_parent", string="Téléphone du parent")
    creneau_id = fields.Many2one(
        "supro.creneau", string="Créneau", required=True, tracking=True, index=True,
        domain="[('state', '=', 'ouvert')]",
    )
    product_id = fields.Many2one(related="creneau_id.product_id", string="Cours", store=True)
    matiere_cours = fields.Char(string="Matière", compute="_compute_matiere_cours", store=True, translate=False)
    niveau = fields.Selection(related="creneau_id.niveau", string="Niveau du créneau", store=True)
    professeur_id = fields.Many2one(related="creneau_id.professeur_id", string="Professeur", store=True)
    tarif_mensuel = fields.Float(string="Tarif mensuel (DH)", tracking=True,
                                 help="Repris du cours à la confirmation ; modifiable (remise, bourse...).")
    date_debut = fields.Date(string="Début", required=True, default=fields.Date.context_today, tracking=True)
    date_fin = fields.Date(string="Fin", required=True,
                           default=lambda self: _fin_annee_scolaire(fields.Date.context_today(self)))
    sale_order_id = fields.Many2one("sale.order", string="Commande client", copy=False,
                                    groups="sales_team.group_sale_salesman")
    state = fields.Selection(
        [("brouillon", "Brouillon"), ("active", "Active"), ("suspendue", "Suspendue"),
         ("terminee", "Terminée"), ("annulee", "Annulée")],
        string="État", default="brouillon", required=True, tracking=True, copy=False,
    )
    echeance_ids = fields.One2many("supro.echeance", "inscription_id", string="Échéances", copy=False,
                                   groups="supro_soutien.group_supro_secretariat")
    montant_paye = fields.Float(string="Payé (DH)", compute="_compute_montants", store=True)
    montant_restant = fields.Float(string="Reste à payer (DH)", compute="_compute_montants", store=True)
    # compute_sudo : un professeur (sans acces aux paiements) voit quand meme l'indicateur de retard
    nb_echeances_retard = fields.Integer(string="Échéances en retard", compute="_compute_retard", compute_sudo=True)
    en_retard = fields.Boolean(string="Paiement en retard", compute="_compute_retard", search="_search_en_retard",
                               compute_sudo=True)
    note = fields.Html(string="Notes")

    # ------------------------------------------------------------------ calculs
    @api.depends("creneau_id.matiere_cours")
    def _compute_matiere_cours(self):
        for i in self:
            i.matiere_cours = i.creneau_id.matiere_cours

    @api.depends("echeance_ids.state", "echeance_ids.montant")
    def _compute_montants(self):
        for i in self:
            i.montant_paye = sum(i.echeance_ids.filtered(lambda e: e.state == "payee").mapped("montant"))
            i.montant_restant = sum(i.echeance_ids.filtered(lambda e: e.state == "a_payer").mapped("montant"))

    def _compute_retard(self):
        for i in self:
            n = len(i.echeance_ids.filtered("en_retard"))
            i.nb_echeances_retard = n
            i.en_retard = n > 0

    def _search_en_retard(self, operator, value):
        today = fields.Date.context_today(self)
        ids = self.env["supro.echeance"].sudo().search(
            [("state", "=", "a_payer"), ("date_echeance", "<", today)]).inscription_id.ids
        return [("id", "in" if recherche_positive(operator, value) else "not in", ids)]

    # ------------------------------------------------------------------ creation
    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get("name", "Nouvelle") == "Nouvelle":
                vals["name"] = self.env["ir.sequence"].next_by_code("supro.inscription") or "Nouvelle"
        return super().create(vals_list)

    @api.onchange("creneau_id")
    def _onchange_creneau_id(self):
        if self.creneau_id:
            self.tarif_mensuel = self.creneau_id.tarif_mensuel

    # ------------------------------------------------------------ regles metier
    @api.constrains("date_debut", "date_fin")
    def _check_dates(self):
        for i in self:
            if i.date_fin < i.date_debut:
                raise ValidationError("La date de fin ne peut pas être antérieure à la date de début.")

    @api.constrains("eleve_id", "creneau_id")
    def _check_niveau(self):
        labels = dict(NIVEAUX)
        for i in self:
            if i.eleve_id.niveau_scolaire and i.creneau_id.niveau and i.eleve_id.niveau_scolaire != i.creneau_id.niveau:
                raise ValidationError(
                    "Niveau incompatible : %s est en %s, mais le créneau « %s » est pour le niveau %s." % (
                        i.eleve_id.name, labels[i.eleve_id.niveau_scolaire],
                        i.creneau_id.name, labels[i.creneau_id.niveau]))

    @api.constrains("eleve_id", "creneau_id", "state")
    def _check_doublon(self):
        for i in self.filtered(lambda x: x.state in ("brouillon", "active", "suspendue")):
            doublon = self.search_count([
                ("id", "!=", i.id), ("eleve_id", "=", i.eleve_id.id), ("creneau_id", "=", i.creneau_id.id),
                ("state", "in", ["brouillon", "active", "suspendue"]),
            ])
            if doublon:
                raise ValidationError("%s est déjà inscrit(e) à ce créneau." % i.eleve_id.name)

    @api.constrains("state", "creneau_id")
    def _check_capacite(self):
        for i in self.filtered(lambda x: x.state == "active"):
            nb = self.search_count([("creneau_id", "=", i.creneau_id.id), ("state", "in", ["active", "suspendue"])])
            if nb > i.creneau_id.capacite:
                raise ValidationError("Le créneau « %s » est complet (%d places)." % (
                    i.creneau_id.name, i.creneau_id.capacite))

    # ------------------------------------------------------------------ echeances
    def _generer_echeances(self):
        """Une échéance par mois, du mois de début au mois de fin, payable le 5 du mois."""
        Echeance = self.env["supro.echeance"]
        for i in self:
            mois_existants = set(i.echeance_ids.mapped("mois"))
            mois = i.date_debut.replace(day=1)
            fin = i.date_fin.replace(day=1)
            vals = []
            while mois <= fin:
                if mois not in mois_existants:
                    vals.append({
                        "inscription_id": i.id,
                        "mois": mois,
                        "date_echeance": mois + relativedelta(days=4),
                        "montant": i.tarif_mensuel,
                    })
                mois += relativedelta(months=1)
            Echeance.create(vals)

    # ----------------------------------------------------------------- actions
    def action_confirmer(self):
        for i in self:
            if i.state != "brouillon":
                continue
            if i.creneau_id.state != "ouvert":
                raise UserError("Le créneau « %s » n'est pas ouvert aux inscriptions." % i.creneau_id.name)
            if not i.tarif_mensuel:
                i.tarif_mensuel = i.creneau_id.tarif_mensuel
            i.state = "active"
            i._generer_echeances()
            i.message_post(body="Inscription confirmée : %d échéance(s) mensuelle(s) générée(s)." % len(i.echeance_ids))

    def action_suspendre(self):
        self.filtered(lambda i: i.state == "active").write({"state": "suspendue"})

    def action_reactiver(self):
        self.filtered(lambda i: i.state == "suspendue").write({"state": "active"})

    def action_terminer(self):
        today = fields.Date.context_today(self)
        for i in self:
            retards = i.echeance_ids.filtered("en_retard")
            if retards:
                raise UserError(
                    "Clôture impossible : %s a %d échéance(s) en retard (%.2f DH). "
                    "Enregistrez les paiements avant de terminer l'inscription." % (
                        i.eleve_id.name, len(retards), sum(retards.mapped("montant"))))
            i.echeance_ids.filtered(lambda e: e.state == "a_payer" and e.mois > today).write({"state": "annulee"})
            i.state = "terminee"

    def action_annuler(self):
        for i in self:
            i.echeance_ids.filtered(lambda e: e.state == "a_payer").write({"state": "annulee"})
            i.state = "annulee"

    def action_brouillon(self):
        self.filtered(lambda i: i.state == "annulee").write({"state": "brouillon"})

    def action_voir_echeances(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": "Échéances - %s" % self.name,
            "res_model": "supro.echeance",
            "view_mode": "list,form",
            "domain": [("inscription_id", "=", self.id)],
        }

    @api.ondelete(at_uninstall=False)
    def _unlink_seulement_brouillon_annulee(self):
        for i in self:
            if i.state not in ("brouillon", "annulee"):
                raise UserError("Seules les inscriptions en brouillon ou annulées peuvent être supprimées (%s)." % i.name)