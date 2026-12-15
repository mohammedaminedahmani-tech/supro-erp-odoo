{
    "name": "Supro - Soutien scolaire",
    "version": "19.0.1.0.0",
    "summary": "Créneaux de cours, inscriptions des élèves et suivi des paiements mensuels",
    "description": """
Module métier du Centre Supro (cours de soutien pour lycéens).

Modèles
-------
* supro.creneau     : créneau de cours (matière/niveau = variante produit, professeur, jour, horaire, capacité)
* supro.inscription : inscription d'un élève à un créneau, sur une période (septembre -> juin)
* supro.echeance    : échéance de paiement mensuelle d'une inscription

Règles métier
-------------
* heure de fin > heure de début ; capacité > 0
* un professeur ne peut pas avoir deux créneaux qui se chevauchent
* le niveau de l'élève doit correspondre au niveau du créneau
* inscription impossible dans un créneau fermé ou complet ; pas de double inscription
* date de fin >= date de début
* clôture d'une inscription impossible s'il reste des échéances en retard
* une échéance payée ne peut pas être supprimée ; le mode de paiement est obligatoire

Sécurité
--------
Groupes Professeur / Secrétariat / Responsable, droits par modèle et règle
d'enregistrement : un professeur ne voit que ses propres créneaux et inscriptions.
    """,
    "author": "Centre Supro",
    "category": "Services/Soutien scolaire",
    "license": "LGPL-3",
    "depends": ["mail", "hr", "sale", "supro_contacts"],
    "data": [
        "security/supro_security.xml",
        "security/ir.model.access.csv",
        "data/supro_sequence.xml",
        "views/supro_creneau_views.xml",
        "views/supro_inscription_views.xml",
        "views/supro_echeance_views.xml",
        "views/res_partner_views.xml",
        "views/supro_menus.xml",
    ],
    "installable": True,
    "application": True,
}
