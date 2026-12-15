from odoo import api, fields, models
from odoo.exceptions import UserError

from .supro_creneau import recherche_positive

MOIS_FR = ["Janvier", "Février", "Mars", "Avril", "Mai", "Juin", "Juillet",
           "Août", "Septembre", "Octobre", "Novembre", "Décembre"]


class SuproEcheance(models.Model):
    _name = "supro.echeance"
    _description = "Échéance de paiement mensuelle"
    _inherit = ["mail.thread"]
    _order = "date_echeance, id"

    name = fields.Char(string="Échéance", compute="_compute_name", store=True)
    inscription_id = fields.Many2one("supro.inscription", string="Inscription", required=True,
                                     ondelete="cascade", index=True)
    eleve_id = fields.Many2one(related="inscription_id.eleve_id", string="Élève", store=True)
    creneau_id = fields.Many2one(related="inscription_id.creneau_id", string="Créneau", store=True)
    product_id = fields.Many2one(related="inscription_id.product_id", string="Cours", store=True)
    matiere_cours = fields.Char(string="Matière", compute="_compute_matiere_cours", store=True, translate=False)
    professeur_id = fields.Many2one(related="inscription_id.professeur_id", string="Professeur", store=True)
    mois = fields.Date(string="Mois", required=True, help="Premier jour du mois facturé.")
    date_echeance = fields.Date(string="À payer avant le", required=True)
    montant = fields.Float(string="Montant (DH)", required=True)
    state = fields.Selection(
        [("a_payer", "À payer"), ("payee", "Payée"), ("annulee", "Annulée")],
        string="État", default="a_payer", required=True, tracking=True,
    )
    date_paiement = fields.Date(string="Payée le", tracking=True)
    mode_paiement = fields.Selection(
        [("especes", "Espèces"), ("virement", "Virement"), ("cheque", "Chèque"), ("carte", "Carte")],
        string="Mode de paiement", default="especes", tracking=True,
    )
    en_retard = fields.Boolean(string="En retard", compute="_compute_retard", search="_search_en_retard")
    jours_retard = fields.Integer(string="Jours de retard", compute="_compute_retard")

    @api.depends("inscription_id.matiere_cours")
    def _compute_matiere_cours(self):
        for e in self:
            e.matiere_cours = e.inscription_id.matiere_cours

    @api.depends("inscription_id.name", "mois")
    def _compute_name(self):
        for e in self:
            e.name = "%s - %s %s" % (e.inscription_id.name or "", MOIS_FR[e.mois.month - 1], e.mois.year) \
                if e.mois else (e.inscription_id.name or "")

    def _compute_retard(self):
        today = fields.Date.context_today(self)
        for e in self:
            retard = e.state == "a_payer" and e.date_echeance and e.date_echeance < today
            e.en_retard = bool(retard)
            e.jours_retard = (today - e.date_echeance).days if retard else 0

    def _search_en_retard(self, operator, value):
        today = fields.Date.context_today(self)
        en_retard = [("state", "=", "a_payer"), ("date_echeance", "<", today)]
        if recherche_positive(operator, value):
            return en_retard
        return ["!", "&"] + en_retard

    # ----------------------------------------------------------------- actions
    def action_payer(self):
        for e in self:
            if e.state != "a_payer":
                continue
            if not e.mode_paiement:
                raise UserError("Indiquez le mode de paiement avant d'enregistrer le paiement de %s." % e.name)
            e.write({"state": "payee", "date_paiement": e.date_paiement or fields.Date.context_today(self)})

    def action_annuler_paiement(self):
        self.filtered(lambda e: e.state == "payee").write({"state": "a_payer", "date_paiement": False})

    @api.ondelete(at_uninstall=False)
    def _unlink_sauf_payee(self):
        if self.filtered(lambda e: e.state == "payee"):
            raise UserError("Une échéance payée ne peut pas être supprimée (traçabilité des paiements).")
