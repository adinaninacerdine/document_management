# models/document_tag.py
from odoo import models, fields, api

class DocumentTag(models.Model):
    _name = 'document.tag'
    _description = 'Tag de Document'
    _order = 'name'
    
    name = fields.Char(
        string='Nom du Tag',
        required=True
    )
    
    color = fields.Integer(
        string='Couleur',
        default=1
    )
    
    document_ids = fields.Many2many(
        'document.document',
        'document_tag_rel',
        'tag_id',
        'document_id',
        string='Documents'
    )
    
    document_count = fields.Integer(
        string='Nombre de Documents',
        compute='_compute_document_count'
    )
    
    @api.depends('document_ids')
    def _compute_document_count(self):
        for tag in self:
            tag.document_count = len(tag.document_ids)

# models/document_category.py
from odoo import models, fields

class DocumentCategory(models.Model):
    _name = 'document.category'
    _description = 'Catégorie de Document'
    _order = 'sequence, name'
    
    name = fields.Char(
        string='Nom de la Catégorie',
        required=True
    )
    
    code = fields.Char(
        string='Code',
        required=True
    )
    
    parent_id = fields.Many2one(
        'document.category',
        string='Catégorie Parente'
    )
    
    child_ids = fields.One2many(
        'document.category',
        'parent_id',
        string='Sous-Catégories'
    )
    
    sequence = fields.Integer(
        string='Séquence',
        default=10
    )
    
    color = fields.Integer(
        string='Couleur'
    )
    
    document_ids = fields.One2many(
        'document.document',
        'category_id',
        string='Documents'
    )

# models/document_workflow.py
from odoo import models, fields, api

class DocumentStage(models.Model):
    _name = 'document.stage'
    _description = 'Étape de Document'
    _order = 'sequence, name'
    
    name = fields.Char(
        string='Nom de l\'Étape',
        required=True
    )
    
    sequence = fields.Integer(
        string='Séquence',
        default=10
    )
    
    is_default = fields.Boolean(
        string='Étape par Défaut'
    )
    
    is_closed = fields.Boolean(
        string='Étape Fermée'
    )
    
    fold_in_kanban = fields.Boolean(
        string='Replié dans Kanban'
    )
    
    requirements = fields.Text(
        string='Exigences',
        help='Conditions à remplir pour cette étape'
    )