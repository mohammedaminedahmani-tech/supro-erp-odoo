from collections import defaultdict
from datetime import date, datetime, time

from dateutil.relativedelta import relativedelta

from odoo import api, fields, models
from odoo.exceptions import AccessError

MOIS_COURTS = ["Janv.", "Févr.", "Mars", "Avr.", "Mai", "Juin",
               "Juil.", "Août", "Sept.", "Oct.", "Nov.", "Déc."]
SEUIL_STOCK_BAS = 5

DEFINITIONS = [
    ("Chiffre d'affaires", "Somme HT des commandes clients confirmées (état « Commande client ») dont la date de "
                           "commande est dans la période. Les devis sont exclus. Cours et guides sont sans TVA : HT = TTC."),
    ("Commandes confirmées", "Nombre de commandes clients confirmées dans la période (mêmes règles que le CA)."),
    ("Achats", "Somme HT des bons de commande fournisseurs confirmés (date de confirmation dans la période). "
               "Les demandes de prix non confirmées sont exclues."),
    ("Élèves actifs", "Nombre d'élèves distincts ayant au moins une inscription active ou suspendue, à aujourd'hui "
                      "(indicateur instantané, non filtré par période)."),
    ("Encaissements scolarité", "Somme des échéances mensuelles payées dont la date de paiement est dans la période."),
    ("Impayés en retard", "Somme des échéances « À payer » dont la date limite (le 5 du mois) est dépassée, "
                          "à aujourd'hui (non filtré par période)."),
    ("Meilleurs produits / services", "Classement par montant HT vendu sur les commandes confirmées de la période."),
    ("Principaux fournisseurs", "Classement par montant HT des bons de commande confirmés de la période."),
    ("Stock bas", "Produits stockés dont la quantité disponible est inférieure ou égale à %d." % SEUIL_STOCK_BAS),
]


class SuproDashboard(models.AbstractModel):
    _name = "supro.dashboard"
    _description = "Tableau de bord du Centre Supro"

    # ------------------------------------------------------------------ outils
    @api.model
    def _periode(self, period):
        today = fields.Date.context_today(self)
        debut_annee = date(today.year if today.month >= 9 else today.year - 1, 9, 1)
        if period == "mois":
            start, label = today.replace(day=1), "Ce mois"
        elif period == "trimestre":
            start, label = date(today.year, 3 * ((today.month - 1) // 3) + 1, 1), "Ce trimestre"
        elif period == "annee":
            start, label = debut_annee, "Année scolaire %d-%d" % (debut_annee.year, debut_annee.year + 1)
        else:
            start, label = None, "Toutes les données"
        return start, today, debut_annee, label

    @api.model
    def _act(self, name, model, domain, views=("list", "form"), context=None):
        return {
            "type": "ir.actions.act_window", "name": name, "res_model": model, "domain": domain,
            "views": [[False, v] for v in views], "target": "current", "context": context or {},
        }

    @api.model
    def _safe(self, fn, default=None):
        """Les calculs respectent les droits de l'utilisateur : un bloc inaccessible renvoie None."""
        try:
            return fn()
        except AccessError:
            return default

    # --------------------------------------------------------------- donnees
    @api.model
    def get_data(self, period="annee"):
        start, today, debut_annee, label = self._periode(period)
        dt_start = fields.Datetime.to_string(datetime.combine(start, time.min)) if start else False

        dom_so = [("state", "=", "sale")] + ([("date_order", ">=", dt_start)] if start else [])
        dom_po = [("state", "in", ["purchase", "done"])] + ([("date_approve", ">=", dt_start)] if start else [])
        dom_paye = [("state", "=", "payee")] + ([("date_paiement", ">=", start)] if start else [])
        dom_retard = [("en_retard", "=", True)]
        dom_ins_actives = [("state", "in", ["active", "suspendue"])]

        SO, PO = self.env["sale.order"], self.env["purchase.order"]
        Ech, Ins = self.env["supro.echeance"], self.env["supro.inscription"]

        # ---------------- KPI
        commandes = self._safe(lambda: SO.search(dom_so), SO)
        achats = self._safe(lambda: PO.search(dom_po), PO)
        payees = self._safe(lambda: Ech.search(dom_paye), Ech)
        retards = self._safe(lambda: Ech.search(dom_retard), Ech)
        inscriptions = self._safe(lambda: Ins.search(dom_ins_actives), Ins)

        kpis = [
            {"key": "ca", "label": "Chiffre d'affaires (HT)", "type": "money", "icon": "fa-line-chart",
             "color": "#1F3A68", "value": sum(commandes.mapped("amount_untaxed")),
             "action": self._act("Commandes confirmées", "sale.order", dom_so)},
            {"key": "commandes", "label": "Commandes confirmées", "type": "int", "icon": "fa-shopping-cart",
             "color": "#1F3A68", "value": len(commandes),
             "action": self._act("Commandes confirmées", "sale.order", dom_so)},
            {"key": "achats", "label": "Achats (HT)", "type": "money", "icon": "fa-truck",
             "color": "#6C757D", "value": sum(achats.mapped("amount_untaxed")),
             "action": self._act("Achats confirmés", "purchase.order", dom_po)},
            {"key": "eleves", "label": "Élèves actifs", "type": "int", "icon": "fa-graduation-cap",
             "color": "#F28C28", "value": len(inscriptions.mapped("eleve_id")),
             "action": self._act("Inscriptions actives", "supro.inscription", dom_ins_actives)},
            {"key": "encaisse", "label": "Encaissements scolarité", "type": "money", "icon": "fa-money",
             "color": "#198754", "value": sum(payees.mapped("montant")),
             "action": self._act("Échéances payées", "supro.echeance", dom_paye)},
            {"key": "retard", "label": "Impayés en retard", "type": "money", "icon": "fa-exclamation-triangle",
             "color": "#DC3545", "value": sum(retards.mapped("montant")),
             "sub": "%d échéance(s)" % len(retards),
             "action": self._act("Paiements en retard", "supro.echeance", dom_retard)},
        ]

        # ---------------- graphiques
        # Encaissements par mois sur l'annee scolaire (septembre -> juin), independant du filtre
        mois_rows = []
        for k in range(10):
            m0 = debut_annee + relativedelta(months=k)
            m1 = m0 + relativedelta(months=1)
            dom_mois = [("state", "=", "payee"), ("date_paiement", ">=", m0), ("date_paiement", "<", m1)]
            total = sum(self._safe(lambda: Ech.search(dom_mois), Ech).mapped("montant"))
            mois_rows.append({"label": MOIS_COURTS[m0.month - 1], "value": total, "future": m0 > today})

        par_prof = defaultdict(int)
        for i in inscriptions:
            par_prof[i.professeur_id.name or "?"] += 1
        prof_rows = [{"label": k, "value": v} for k, v in sorted(par_prof.items(), key=lambda x: -x[1])]

        pipe_rows = []
        leads = self._safe(lambda: self.env["crm.lead"].search([("type", "=", "opportunity")]), None)
        if leads is not None:
            par_etape = defaultdict(lambda: [0, 0.0])
            for lead in leads:
                par_etape[(lead.stage_id.sequence, lead.stage_id.name)][0] += 1
                par_etape[(lead.stage_id.sequence, lead.stage_id.name)][1] += lead.expected_revenue
            pipe_rows = [{"label": k[1], "value": v[0], "extra": v[1]} for k, v in sorted(par_etape.items())]

        charts = [
            {"key": "encaissements", "title": "Encaissements de scolarité par mois (DH)", "type": "money",
             "rows": mois_rows, "max": max([r["value"] for r in mois_rows] + [1])},
            {"key": "profs", "title": "Élèves inscrits par professeur", "type": "int",
             "rows": prof_rows, "max": max([r["value"] for r in prof_rows] + [1])},
            {"key": "pipeline", "title": "Pipeline CRM : opportunités par étape", "type": "int",
             "rows": pipe_rows, "max": max([r["value"] for r in pipe_rows] + [1])},
        ]

        # ---------------- classements
        top_produits = []
        lignes = self._safe(lambda: self.env["sale.order.line"].search(
            [("order_id", "in", commandes.ids), ("display_type", "=", False)]), None)
        if lignes is not None:
            agg = defaultdict(lambda: [0.0, 0.0])
            for l in lignes:
                agg[l.product_id.display_name][0] += l.product_uom_qty
                agg[l.product_id.display_name][1] += l.price_subtotal
            top_produits = [{"name": k, "qty": v[0], "amount": v[1]}
                            for k, v in sorted(agg.items(), key=lambda x: -x[1][1])[:5]]

        agg_f = defaultdict(float)
        for po in achats:
            agg_f[po.partner_id.name] += po.amount_untaxed
        top_fournisseurs = [{"name": k, "amount": v} for k, v in sorted(agg_f.items(), key=lambda x: -x[1])[:5]]

        # ---------------- alertes
        alerts = []
        par_eleve = defaultdict(lambda: [0, 0.0])
        for e in retards:
            par_eleve[e.eleve_id.name][0] += 1
            par_eleve[e.eleve_id.name][1] += e.montant
        alerts.append({
            "key": "retards", "label": "Paiements en retard", "level": "danger", "count": len(retards),
            "items": ["%s : %d échéance(s), %d DH" % (k, v[0], v[1]) for k, v in
                      sorted(par_eleve.items(), key=lambda x: -x[1][1])[:5]],
            "action": self._act("Paiements en retard", "supro.echeance", dom_retard),
        })

        produits = self._safe(lambda: self.env["product.product"].search([("is_storable", "=", True)]), None)
        if produits is not None:
            bas = produits.filtered(lambda p: p.qty_available <= SEUIL_STOCK_BAS)
            alerts.append({
                "key": "stock", "label": "Stock bas (≤ %d)" % SEUIL_STOCK_BAS, "level": "warning", "count": len(bas),
                "items": ["%s : %g en stock" % (p.display_name, p.qty_available) for p in bas[:5]],
                "action": self._act("Produits en stock bas", "product.product", [("id", "in", bas.ids)]),
            })

        dom_recep = [("picking_type_code", "=", "incoming"), ("state", "in", ["confirmed", "waiting", "assigned"])]
        receptions = self._safe(lambda: self.env["stock.picking"].search(dom_recep), None)
        if receptions is not None:
            alerts.append({
                "key": "receptions", "label": "Réceptions en attente", "level": "warning", "count": len(receptions),
                "items": ["%s : %s" % (r.name, r.partner_id.name or "") for r in receptions[:5]],
                "action": self._act("Réceptions en attente", "stock.picking", dom_recep),
            })

        dom_relance = [("type", "=", "opportunity"), ("stage_id.is_won", "=", False),
                       ("activity_date_deadline", "<=", today)]
        relances = self._safe(lambda: self.env["crm.lead"].search(dom_relance), None)
        if relances is not None:
            alerts.append({
                "key": "relances", "label": "Opportunités à relancer", "level": "warning", "count": len(relances),
                "items": [r.name for r in relances[:5]],
                "action": self._act("Opportunités à relancer", "crm.lead", dom_relance),
            })

        dom_complet = [("est_complet", "=", True), ("state", "=", "ouvert")]
        complets = self._safe(lambda: self.env["supro.creneau"].search(dom_complet), self.env["supro.creneau"])
        alerts.append({
            "key": "complets", "label": "Créneaux complets", "level": "info", "count": len(complets),
            "items": [c.name for c in complets[:5]],
            "action": self._act("Créneaux complets", "supro.creneau", dom_complet),
        })

        return {
            "period": period,
            "period_label": "%s : du %s au %s" % (label, start.strftime("%d/%m/%Y"), today.strftime("%d/%m/%Y"))
                            if start else label,
            "kpis": kpis,
            "charts": charts,
            "top_produits": top_produits,
            "top_fournisseurs": top_fournisseurs,
            "alerts": alerts,
            "definitions": [{"label": a, "text": b} for a, b in DEFINITIONS],
        }
