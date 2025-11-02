# __manifest__.py
{
    'name': 'Document Management System',
    'version': '18.0.1.0.0',
    'category': 'Document Management',
    'sequence': 10,
    'summary': 'Système complet de gestion documentaire pour Odoo 18 Community',
    'description': """
Document Management System pour Odoo 18 CE
===========================================

Fonctionnalités principales:
-----------------------------
* Gestion de documents avec versioning
* Organisation par dossiers hiérarchiques
* Système de tags et catégories
* Workflow d'approbation configurable
* Gestion des permissions avancée
* Recherche full-text
* Prévisualisation de documents
* Partage sécurisé
* Intégration avec email
* Support multi-formats
* Audit trail complet
    """,
    'author': 'Nacer KRAA',
    'website': 'https://github.com/adinaninacerdine/document_management',
    'depends': [
        'base',
        'mail',
        'web',
        'portal',
    ],
    'data': [
        # Sécurité
        'security/document_security.xml',
        'security/ir.model.access.csv',
        
        # Données
        'data/document_sequence.xml',
        'data/document_stages.xml',
        'data/mail_template_data.xml',
        
        # Vues
        'views/document_views.xml',
        'views/document_folder_views.xml',
        'views/document_tag_views.xml',
        'views/document_category_views.xml',
        'views/document_workflow_views.xml',
        'views/res_config_settings_views.xml',
        'views/menu_views.xml',
        'views/portal_templates.xml',
        
        # Wizards
        'wizards/document_share_wizard_views.xml',
        'wizards/document_bulk_action_views.xml',
        
        # Reports
        'reports/document_report.xml',
    ],
    'demo': [
        'demo/document_demo.xml',
    ],
    'assets': {
        'web.assets_backend': [
            'document_management/static/src/scss/document_style.scss',
            'document_management/static/src/js/document_widget.js',
            'document_management/static/src/js/document_preview.js',
            'document_management/static/src/xml/document_templates.xml',
        ],
        'web.assets_frontend': [
            'document_management/static/src/scss/portal_document.scss',
            'document_management/static/src/js/portal_document.js',
        ],
    },
    'installable': True,
    'application': True,
    'auto_install': False,
    'license': 'LGPL-3',
    'images': ['static/description/banner.png'],
    'external_dependencies': {
        'python': ['PyPDF2', 'python-magic'],
    },
}