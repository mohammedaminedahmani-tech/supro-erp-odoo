{
    "name": "Supro - Tableau de bord",
    "version": "19.0.1.0.0",
    "summary": "Tableau de bord décisionnel du Centre Supro (ventes, achats, scolarité, stock, CRM)",
    "description": """
Tableau de bord décisionnel calculé en direct à partir des données Odoo :

* 6 indicateurs (KPI) : chiffre d'affaires, commandes, achats, élèves actifs,
  encaissements de scolarité, impayés en retard
* graphiques : encaissements par mois, élèves par professeur, pipeline CRM
* classements : meilleurs produits/services, principaux fournisseurs
* zone d'alertes : paiements en retard, stock bas, réceptions en attente,
  opportunités à relancer, créneaux complets
* filtre par période et accès aux documents sources (clic sur un indicateur)
* définition de chaque indicateur affichée sur la page

Les calculs s'exécutent avec les droits de l'utilisateur connecté.
    """,
    "author": "Centre Supro",
    "category": "Services/Soutien scolaire",
    "license": "LGPL-3",
    "depends": ["supro_soutien", "sale", "purchase", "stock", "crm"],
    "data": [
        "views/supro_dashboard_views.xml",
    ],
    "assets": {
        "web.assets_backend": [
            "supro_dashboard/static/src/dashboard/*",
        ],
    },
    "installable": True,
    "application": False,
}
