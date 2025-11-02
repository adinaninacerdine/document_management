# models/document_document.py
from odoo import models, fields, api, _
from odoo.exceptions import UserError, ValidationError, AccessError
from odoo.tools import config, human_size
import base64
import hashlib
import mimetypes
import json
from datetime import datetime, timedelta

class DocumentDocument(models.Model):
    _name = 'document.document'
    _description = 'Document'
    _inherit = ['mail.thread', 'mail.activity.mixin', 'portal.mixin']
    _order = 'create_date desc'
    _rec_name = 'name'

    # Champs de base
    name = fields.Char(
        string='Nom du Document',
        required=True,
        tracking=True,
        index=True
    )
    
    reference = fields.Char(
        string='Référence',
        readonly=True,
        copy=False,
        index=True,
        default=lambda self: _('New')
    )
    
    active = fields.Boolean(
        string='Actif',
        default=True
    )
    
    # Fichier
    file = fields.Binary(
        string='Fichier',
        required=True,
        attachment=True
    )
    
    file_name = fields.Char(
        string='Nom du Fichier',
        required=True
    )
    
    file_size = fields.Integer(
        string='Taille',
        compute='_compute_file_info',
        store=True,
        help='Taille du fichier en octets'
    )
    
    file_size_display = fields.Char(
        string='Taille (Affichage)',
        compute='_compute_file_info',
        store=True
    )
    
    file_type = fields.Char(
        string='Type de Fichier',
        compute='_compute_file_info',
        store=True
    )
    
    mime_type = fields.Char(
        string='Type MIME',
        compute='_compute_file_info',
        store=True
    )
    
    # Organisation
    folder_id = fields.Many2one(
        'document.folder',
        string='Dossier',
        ondelete='restrict',
        tracking=True
    )
    
    category_id = fields.Many2one(
        'document.category',
        string='Catégorie',
        tracking=True
    )
    
    tag_ids = fields.Many2many(
        'document.tag',
        'document_tag_rel',
        'document_id',
        'tag_id',
        string='Tags'
    )
    
    # Versioning
    version = fields.Char(
        string='Version',
        default='1.0',
        readonly=True,
        tracking=True
    )
    
    parent_id = fields.Many2one(
        'document.document',
        string='Document Parent',
        ondelete='cascade'
    )
    
    child_ids = fields.One2many(
        'document.document',
        'parent_id',
        string='Versions'
    )
    
    is_current_version = fields.Boolean(
        string='Version Actuelle',
        default=True,
        tracking=True
    )
    
    # Métadonnées
    description = fields.Text(
        string='Description',
        tracking=True
    )
    
    keywords = fields.Text(
        string='Mots-clés',
        help='Mots-clés séparés par des virgules'
    )
    
    checksum = fields.Char(
        string='Checksum (MD5)',
        readonly=True
    )
    
    # Workflow et État
    stage_id = fields.Many2one(
        'document.stage',
        string='Étape',
        tracking=True,
        group_expand='_read_group_stage_ids',
        default=lambda self: self._default_stage_id()
    )
    
    state = fields.Selection([
        ('draft', 'Brouillon'),
        ('pending_approval', 'En Attente d\'Approbation'),
        ('approved', 'Approuvé'),
        ('rejected', 'Rejeté'),
        ('archived', 'Archivé'),
        ('expired', 'Expiré')
    ], string='État', default='draft', tracking=True, index=True)
    
    priority = fields.Selection([
        ('0', 'Normal'),
        ('1', 'Faible'),
        ('2', 'Élevé'),
        ('3', 'Urgent')
    ], string='Priorité', default='0', index=True)
    
    # Sécurité et Permissions
    owner_id = fields.Many2one(
        'res.users',
        string='Propriétaire',
        default=lambda self: self.env.user,
        tracking=True,
        required=True
    )
    
    access_level = fields.Selection([
        ('public', 'Public'),
        ('internal', 'Interne'),
        ('confidential', 'Confidentiel'),
        ('secret', 'Secret')
    ], string='Niveau d\'Accès', default='internal', tracking=True)
    
    allowed_user_ids = fields.Many2many(
        'res.users',
        'document_user_rel',
        'document_id',
        'user_id',
        string='Utilisateurs Autorisés'
    )
    
    allowed_group_ids = fields.Many2many(
        'res.groups',
        'document_group_rel',
        'document_id',
        'group_id',
        string='Groupes Autorisés'
    )
    
    # Dates importantes
    date_deadline = fields.Date(
        string='Date Limite',
        tracking=True
    )
    
    expiry_date = fields.Date(
        string='Date d\'Expiration',
        tracking=True
    )
    
    is_expired = fields.Boolean(
        string='Expiré',
        compute='_compute_is_expired',
        store=True
    )
    
    # Statistiques
    download_count = fields.Integer(
        string='Téléchargements',
        default=0,
        readonly=True
    )
    
    view_count = fields.Integer(
        string='Vues',
        default=0,
        readonly=True
    )
    
    last_access_date = fields.Datetime(
        string='Dernier Accès'
    )
    
    last_access_user_id = fields.Many2one(
        'res.users',
        string='Dernier Utilisateur'
    )
    
    # Champs relationnels
    company_id = fields.Many2one(
        'res.company',
        string='Société',
        default=lambda self: self.env.company,
        required=True
    )
    
    partner_id = fields.Many2one(
        'res.partner',
        string='Partenaire',
        tracking=True
    )
    
    # Lien vers d'autres modèles (dynamique)
    res_model = fields.Char(
        string='Modèle Lié'
    )
    
    res_id = fields.Integer(
        string='ID Lié'
    )
    
    # Partage
    share_link = fields.Char(
        string='Lien de Partage',
        compute='_compute_share_link'
    )
    
    share_token = fields.Char(
        string='Token de Partage',
        copy=False
    )
    
    share_expiry = fields.Datetime(
        string='Expiration du Partage'
    )
    
    is_shared = fields.Boolean(
        string='Partagé',
        compute='_compute_is_shared'
    )
    
    # Champs calculés pour l'affichage
    color = fields.Integer(
        string='Couleur',
        compute='_compute_color'
    )
    
    can_write = fields.Boolean(
        string='Peut Modifier',
        compute='_compute_access_rights'
    )
    
    can_delete = fields.Boolean(
        string='Peut Supprimer',
        compute='_compute_access_rights'
    )

    @api.model
    def create(self, vals):
        if vals.get('reference', _('New')) == _('New'):
            vals['reference'] = self.env['ir.sequence'].next_by_code(
                'document.document'
            ) or _('New')
        
        # Calculer le checksum
        if vals.get('file'):
            vals['checksum'] = hashlib.md5(
                base64.b64decode(vals['file'])
            ).hexdigest()
        
        # Auto-détection du type MIME
        if vals.get('file_name') and not vals.get('mime_type'):
            mime_type, _ = mimetypes.guess_type(vals['file_name'])
            vals['mime_type'] = mime_type or 'application/octet-stream'
        
        document = super().create(vals)
        
        # Créer l'attachement Odoo
        self.env['ir.attachment'].create({
            'name': document.file_name,
            'datas': document.file,
            'res_model': self._name,
            'res_id': document.id,
            'type': 'binary',
            'mimetype': document.mime_type,
        })
        
        return document
    
    def write(self, vals):
        if vals.get('file'):
            vals['checksum'] = hashlib.md5(
                base64.b64decode(vals['file'])
            ).hexdigest()
            
            # Incrémenter la version si le fichier change
            for doc in self:
                if doc.file != vals['file']:
                    current_version = float(doc.version)
                    vals['version'] = str(current_version + 0.1)
        
        return super().write(vals)
    
    @api.depends('file', 'file_name')
    def _compute_file_info(self):
        for record in self:
            if record.file:
                # Taille
                file_size = len(base64.b64decode(record.file))
                record.file_size = file_size
                record.file_size_display = human_size(file_size)
                
                # Type de fichier
                if record.file_name:
                    extension = record.file_name.split('.')[-1].lower()
                    record.file_type = extension
                    
                    # Type MIME
                    mime_type, _ = mimetypes.guess_type(record.file_name)
                    record.mime_type = mime_type or 'application/octet-stream'
                else:
                    record.file_type = False
                    record.mime_type = 'application/octet-stream'
            else:
                record.file_size = 0
                record.file_size_display = '0 B'
                record.file_type = False
                record.mime_type = False
    
    @api.depends('expiry_date')
    def _compute_is_expired(self):
        today = fields.Date.today()
        for record in self:
            if record.expiry_date:
                record.is_expired = record.expiry_date < today
                if record.is_expired and record.state != 'expired':
                    record.state = 'expired'
            else:
                record.is_expired = False
    
    @api.depends('share_token', 'share_expiry')
    def _compute_is_shared(self):
        now = fields.Datetime.now()
        for record in self:
            record.is_shared = bool(
                record.share_token and 
                (not record.share_expiry or record.share_expiry > now)
            )
    
    def _compute_share_link(self):
        base_url = self.env['ir.config_parameter'].sudo().get_param('web.base.url')
        for record in self:
            if record.share_token:
                record.share_link = f"{base_url}/document/share/{record.share_token}"
            else:
                record.share_link = False
    
    @api.depends('state')
    def _compute_color(self):
        color_mapping = {
            'draft': 7,  # Gris
            'pending_approval': 3,  # Jaune
            'approved': 10,  # Vert
            'rejected': 1,  # Rouge
            'archived': 6,  # Bleu foncé
            'expired': 2,  # Orange
        }
        for record in self:
            record.color = color_mapping.get(record.state, 0)
    
    def _compute_access_rights(self):
        for record in self:
            user = self.env.user
            record.can_write = (
                user == record.owner_id or
                user.has_group('document_management.group_document_manager') or
                user in record.allowed_user_ids
            )
            record.can_delete = (
                user == record.owner_id or
                user.has_group('document_management.group_document_manager')
            )
    
    @api.model
    def _default_stage_id(self):
        return self.env['document.stage'].search(
            [('is_default', '=', True)], limit=1
        )
    
    @api.model
    def _read_group_stage_ids(self, stages, domain, order):
        return self.env['document.stage'].search([])
    
    # Actions
    def action_download(self):
        self.ensure_one()
        self.download_count += 1
        self.last_access_date = fields.Datetime.now()
        self.last_access_user_id = self.env.user
        
        return {
            'type': 'ir.actions.act_url',
            'url': f'/web/content/{self._name}/{self.id}/file/{self.file_name}?download=true',
            'target': 'self',
        }
    
    def action_preview(self):
        self.ensure_one()
        self.view_count += 1
        self.last_access_date = fields.Datetime.now()
        self.last_access_user_id = self.env.user
        
        return {
            'type': 'ir.actions.act_url',
            'url': f'/web/content/{self._name}/{self.id}/file/{self.file_name}',
            'target': 'new',
        }
    
    def action_approve(self):
        for record in self:
            if record.state in ['draft', 'pending_approval']:
                record.state = 'approved'
                record.message_post(
                    body=_("Document approuvé par %s") % self.env.user.name,
                    message_type='notification'
                )
    
    def action_reject(self):
        for record in self:
            if record.state in ['draft', 'pending_approval']:
                record.state = 'rejected'
                record.message_post(
                    body=_("Document rejeté par %s") % self.env.user.name,
                    message_type='notification'
                )
    
    def action_archive(self):
        for record in self:
            record.state = 'archived'
            record.active = False
    
    def action_unarchive(self):
        for record in self:
            record.state = 'draft'
            record.active = True
    
    def action_send_for_approval(self):
        for record in self:
            if record.state == 'draft':
                record.state = 'pending_approval'
                # Créer une activité
                record.activity_schedule(
                    'mail.mail_activity_data_todo',
                    summary=_("Document à approuver : %s") % record.name,
                    user_id=record.owner_id.id
                )
    
    def action_create_version(self):
        self.ensure_one()
        
        # Désactiver l'ancienne version courante
        self.is_current_version = False
        
        # Calculer la nouvelle version
        versions = [float(v.version) for v in self.child_ids]
        next_version = max(versions) + 1.0 if versions else 2.0
        
        # Créer la nouvelle version
        new_version = self.copy({
            'version': str(next_version),
            'parent_id': self.parent_id.id or self.id,
            'is_current_version': True,
            'state': 'draft',
        })
        
        return {
            'type': 'ir.actions.act_window',
            'name': _('Nouvelle Version'),
            'res_model': 'document.document',
            'res_id': new_version.id,
            'view_mode': 'form',
            'target': 'current',
        }
    
    def action_share(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': _('Partager le Document'),
            'res_model': 'document.share.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {
                'default_document_ids': [(6, 0, self.ids)],
            },
        }
    
    def generate_share_token(self):
        import uuid
        for record in self:
            record.share_token = str(uuid.uuid4())
            # Expiration par défaut dans 30 jours
            record.share_expiry = fields.Datetime.now() + timedelta(days=30)
    
    @api.model
    def search_documents(self, query):
        """Recherche avancée dans les documents"""
        domain = [
            '|', '|', '|', '|',
            ('name', 'ilike', query),
            ('description', 'ilike', query),
            ('keywords', 'ilike', query),
            ('file_name', 'ilike', query),
            ('reference', 'ilike', query),
        ]
        return self.search(domain)
    
    def check_access_rule(self, operation):
        """Vérifier les droits d'accès personnalisés"""
        super().check_access_rule(operation)
        
        if operation in ['write', 'unlink']:
            for record in self:
                if not record.can_write and operation == 'write':
                    raise AccessError(
                        _("Vous n'avez pas le droit de modifier ce document.")
                    )
                if not record.can_delete and operation == 'unlink':
                    raise AccessError(
                        _("Vous n'avez pas le droit de supprimer ce document.")
                    )
    
    @api.ondelete(at_uninstall=False)
    def _unlink_except_approved(self):
        if any(doc.state == 'approved' for doc in self):
            raise UserError(_("Impossible de supprimer un document approuvé."))