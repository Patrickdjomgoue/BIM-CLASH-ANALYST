# BIM CLASH ANALYST — prototype multi-projets

## Lancement local
1. Installer Python 3.10 ou supérieur.
2. Ouvrir un terminal dans ce dossier.
3. Exécuter :
   ```bash
   pip install -r requirements.txt
   streamlit run app.py
   ```
4. Le navigateur ouvre l'interface locale.

## Déploiement public
Le projet peut être déployé sur Streamlit Community Cloud en connectant ce dossier à un dépôt GitHub, puis en choisissant `app.py` comme fichier principal. Le déploiement et la publication nécessitent l'accès personnel au compte d'hébergement.

## Formats
- `.xlsx` et `.xlsm` : lecture de la feuille présentant le plus grand nombre de colonnes reconnues.
- PDF numérique : extraction des tableaux avec pdfplumber.
- `.xls` ancien : convertir en `.xlsx`.
- PDF scanné : OCR non intégré dans ce prototype.

## Limites à connaître
- La version actuelle est un prototype fonctionnel à règles déterministes, sans appel à un LLM externe.
- Les propositions correctives sont des pistes génériques conditionnées par les catégories IFC reconnues ; elles doivent être validées par les experts.
- L'estimation de durée est indicative et ne constitue pas une estimation contractuelle.
- Le registre doit respecter les colonnes de référence. Les noms de colonnes courants sont reconnus par alias.
- Les images intégrées au registre ne sont pas encore interprétées automatiquement.
- Ne pas utiliser les résultats comme validation de conception ou autorisation de modifier une structure.

## Évolution recommandée
Ajouter un fournisseur LLM configurable par clé API, une extraction OCR, un contrôle de qualité du parsing PDF, une base de connaissances documentaire versionnée et un jeu de tests métier.
