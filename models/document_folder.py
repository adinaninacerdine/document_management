# models/document_folder.py
from odoo import models, fields, api, _
from odoo.exceptions import ValidationError

class DocumentFolder(models.Model):
    _name = 'document.folder'
    _description = 'Dossier de Documents'
    _parent_store = True
    _parent_name = 'parent_id'
    _rec_name = 'complete_name'
    _order = 'sequence, complete_name'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    
    name = fields.Char(
        string='Nom du Dossier',
        required=True,
        tracking=True
    )
    
    complete_name = fields.Char(
        string='Nom Complet',
        compute='_compute_complete_name',
        store=True
    )
    
    parent_id = fields.Many2one(
        'document.folder',
        string='Dossier Parent',
        ondelete='cascade',
        domain="[('id', '!=', id)]"
    )
    
    parent_path = fields.Char(index=True)
    
    child_ids = fields.One2many(
        'document.folder',
        'parent_id',
        string='Sous-Dossiers'
    )
    
    document_ids = fields.One2many(
        'document.document',
        'folder_id',
        string='Documents'
    )
    
    document_count = fields.Integer(
        string='Nombre de Documents',
        compute='_compute_document_count'
    )
    
    total_document_count = fields.Integer(
        string='Total Documents (avec sous-dossiers)',
        compute='_compute_document_count'
    )
    
    description = fields.Text(
        string='Description',
        tracking=True
    )
    
    sequence = fields.Integer(
        string='Séquence',
        default=10
    )
    
    color = fields.Integer(
        string='Couleur',
        default=0
    )
    
    icon = fields.Char(
        string='Icône',
        default='fa-folder'
    )
    
    # Permissions
    owner_id = fields.Many2one(
        'res.users',
        string='Propriétaire',
        default=lambda self: self.env.user,
        required=True
    )
    
    user_ids = fields.Many2many(
        'res.users',
        'folder_user_rel',
        'folder_id',
        'user_id',
        string='Utilisateurs Autorisés'
    )
    
    group_ids = fields.Many2many(
        'res.groups',
        'folder_group_rel',
        'folder_id',
        'group_id',
        string='Groupes Autorisés'
    )
    
    access_level = fields.Selection([
        ('read', 'Lecture Seule'),
        ('write', 'Lecture/Écriture'),
        ('full', 'Contrôle Total')
    ], string='Niveau d\'Accès', default='write')
    
    is_root = fields.Boolean(
        string='Dossier Racine',
        compute='_compute_is_root'
    )
    
    company_id = fields.Many2one(
        'res.company',
        string='Société',
        default=lambda self: self.env.company
    )
    
    @api.depends('name', 'parent_id.complete_name')
    def _compute_complete_name(self):
        for folder in self:
            if folder.parent_id:
                folder.complete_name = '%s / %s' % (
                    folder.parent_id.complete_name, folder.name
                )
            else:
                folder.complete_name = folder.name
    
    @api.depends('document_ids', 'child_ids.document_ids')
    def _compute_document_count(self):
        for folder in self:
            folder.document_count = len(folder.document_ids)
            
            # Compter les documents dans les sous-dossiers
            total = folder.document_count
            for child in folder.child_ids:
                total += child.total_document_count
            folder.total_document_count = total
    
    @api.depends('parent_id')
    def _compute_is_root(self):
        for folder in self:
            folder.is_root = not folder.parent_id
    
    @api.constrains('parent_id')
    def _check_parent_id(self):
        if not self._check_recursion():
            raise ValidationError(
                _('Erreur ! Vous ne pouvez pas créer de dossiers récursifs.')
            )
    
    def action_open_documents(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': _('Documents dans %s') % self.complete_name,
            'res_model': 'document.document',
            'view_mode': 'tree,kanban,form',
            'domain': [('folder_id', 'child_of', self.id)],
            'context': {'default_folder_id': self.id},
        }
    
    def action_create_subfolder(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': _('Créer un Sous-Dossier'),
            'res_model': 'document.folder',
            'view_mode': 'form',
            'target': 'new',
            'context': {
                'default_parent_id': self.id,
            },
        }
    
    @api.model
    def get_folder_tree(self):
        """Retourner l'arbre complet des dossiers pour l'affichage"""
        folders = self.search([])
        folder_dict = {}
        roots = []
        
        for folder in folders:
            folder_data = {
                'id': folder.id,
                'name': folder.name,
                'complete_name': folder.complete_name,
                'parent_id': folder.parent_id.id if folder.parent_id else False,
                'document_count': folder.document_count,
                'color': folder.color,
                'icon': folder.icon,
                'children': []
            }
            folder_dict[folder.id] = folder_data
            
            if not folder.parent_id:
                roots.append(folder_data)
        
        # Construire l'arbre
        for folder_data in folder_dict.values():
            if folder_data['parent_id']:
                parent = folder_dict.get(folder_data['parent_id'])
                if parent:
                    parent['children'].append(folder_data)
        
        return roots