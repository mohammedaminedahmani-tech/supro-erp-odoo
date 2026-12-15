{
    "name": "Supro - Personnalisation des Contacts",
    "version": "19.0.1.0.0",
    "summary": "Informations scolaires des élèves (niveau, lycée, parent) dans les Contacts",
    "description": """
Module d'extension de l'application Contacts pour le Centre Supro.

* Nouveaux champs sur les contacts : niveau scolaire, lycée, nom et téléphone du parent
* Onglet « Scolarité » dans la fiche contact (personnes uniquement)
* Colonne « Niveau » dans la liste des contacts
* Filtres Élèves / Tronc Commun / 1ère Bac / 2ème Bac, regroupement par niveau,
  recherche par nom du parent
* Menu Contacts > Élèves (élèves regroupés par niveau)

Le cœur d'Odoo n'est pas modifié : tout passe par l'héritage de modèle et de vues.
    """,
    "author": "Centre Supro",
    "category": "Sales/CRM",
    "license": "LGPL-3",
    "depends": ["contacts"],
    "data": [
        "views/res_partner_views.xml",
        "views/res_partner_menus.xml",
    ],
    "installable": True,
    "application": False,
}
