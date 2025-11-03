# -*- coding: utf-8 -*-
# wizards/document_share_wizard.py
from odoo import models, fields, api

class DocumentShareWizard(models.TransientModel):
    _name = 'document.share.wizard'
    _description = 'Assistant de Partage de Documents'

    document_ids = fields.Many2many(
        'document.document',
        string='Documents'
    )

    user_ids = fields.Many2many(
        'res.users',
        string='Utilisateurs'
    )

    send_email = fields.Boolean(
        string='Envoyer un Email',
        default=True
    )

    access_duration = fields.Integer(
        string='Durée d\'Accès (jours)',
        default=30
    )

    message = fields.Text(
        string='Message'
    )

    def action_share(self):
        """Partage les documents avec les utilisateurs sélectionnés"""
        # TODO: Implémenter la logique de partage
        return {'type': 'ir.actions.act_window_close'}
