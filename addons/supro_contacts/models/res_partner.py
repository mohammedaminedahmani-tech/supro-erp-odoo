from odoo import api, fields, models


class ResPartner(models.Model):
    _inherit = "res.partner"

    niveau_scolaire = fields.Selection(
        selection=[
            ("tc", "Tronc Commun"),
            ("1bac", "1ère Bac"),
            ("2bac", "2ème Bac"),
        ],
        string="Niveau scolaire",
        tracking=True,
        help="Niveau du lycéen inscrit (ou prospect) au Centre Supro.",
    )
    lycee = fields.Char(string="Lycée fréquenté")
    nom_parent = fields.Char(string="Nom du parent / tuteur", tracking=True)
    telephone_parent = fields.Char(string="Téléphone du parent")
    est_eleve = fields.Boolean(
        string="Est un élève",
        compute="_compute_est_eleve",
        store=True,
        help="Coché automatiquement dès qu'un niveau scolaire est renseigné.",
    )

    @api.depends("niveau_scolaire")
    def _compute_est_eleve(self):
        for partner in self:
            partner.est_eleve = bool(partner.niveau_scolaire)
