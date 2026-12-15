from odoo import fields, models


class ResPartner(models.Model):
    _inherit = "res.partner"

    supro_inscription_ids = fields.One2many("supro.inscription", "eleve_id", string="Inscriptions Supro")
    supro_inscription_count = fields.Integer(string="Inscriptions", compute="_compute_supro_inscription",
                                             compute_sudo=True)
    supro_montant_restant = fields.Float(string="Reste à payer (DH)", compute="_compute_supro_inscription",
                                         compute_sudo=True)

    def _compute_supro_inscription(self):
        for p in self:
            inscriptions = p.supro_inscription_ids.filtered(lambda i: i.state in ("active", "suspendue"))
            p.supro_inscription_count = len(inscriptions)
            p.supro_montant_restant = sum(inscriptions.mapped("montant_restant"))

    def action_voir_supro_inscriptions(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": "Inscriptions - %s" % self.name,
            "res_model": "supro.inscription",
            "view_mode": "list,form",
            "domain": [("eleve_id", "=", self.id)],
            "context": {"default_eleve_id": self.id},
        }
