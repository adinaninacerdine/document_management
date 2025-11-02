#!/bin/bash
# deploy.sh - Script de déploiement vers GitHub

echo "📦 Préparation du module Document Management pour Odoo 18..."

# Créer le fichier README
cat > README.md << 'EOF'
# Document Management System pour Odoo 18 CE

## Description
Module complet de gestion documentaire pour Odoo 18 Community Edition.

## Fonctionnalités
- 📁 Organisation par dossiers hiérarchiques
- 🏷️ Système de tags et catégories
- 📝 Versioning des documents
- ✅ Workflow d'approbation
- 🔒 Gestion avancée des permissions
- 🔍 Recherche full-text
- 📤 Partage sécurisé
- 📊 Statistiques d'utilisation

## Installation
```bash
# Cloner le repository
git clone https://github.com/adinaninacerdine/document_management.git

# Copier dans le répertoire addons d'Odoo
cp -r document_management /path/to/odoo/addons/

# Redémarrer Odoo et installer le module
```

## Configuration
1. Aller dans Apps > Mettre à jour la liste des applications
2. Rechercher "Document Management"
3. Installer le module
4. Configurer les permissions dans Paramètres > Utilisateurs & Sociétés

## Licence
LGPL-3

## Auteur
Nacer KRAA
EOF

# Créer .gitignore
cat > .gitignore << 'EOF'
*.pyc
__pycache__/
*.pyo
*.egg-info
*.egg
.DS_Store
*.log
.vscode/
.idea/
*.swp
*~
EOF

# Créer la description pour Odoo Apps
mkdir -p static/description
cat > static/description/index.html << 'EOF'
<section class="oe_container">
    <div class="oe_row oe_spaced">
        <h2 class="oe_slogan">Document Management System</h2>
        <h3 class="oe_slogan">Gestion Documentaire Complète pour Odoo 18 CE</h3>
    </div>
</section>
EOF

# Initialiser Git et faire le premier commit
git add .
git commit -m "Initial commit: Document Management System for Odoo 18 CE

- Structure complète du module
- Modèles principaux (Document, Folder, Tag, Category)
- Système de versioning
- Workflow d'approbation
- Gestion des permissions
- Interface utilisateur complète
- Support multi-langues
- API REST intégrée"

# Pousser vers GitHub
git branch -M main
git push -u origin main

echo "✅ Module déployé avec succès vers GitHub!"
echo "📋 Prochaines étapes:"
echo "1. Installer le module dans Odoo 18"
echo "2. Configurer les permissions"
echo "3. Créer les dossiers racines"
echo "4. Commencer à importer des documents"