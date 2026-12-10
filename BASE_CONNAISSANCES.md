# BASE DE CONNAISSANCES — BIM CLASH ANALYST MULTI-PROJETS

## 1. Objet
Référence méthodologique générique pour l'analyse de registres de conflits BIM de projets de construction variés. SNOWDON TOWERS SAMPLE constitue un cas d'essai et non un contexte imposé.

## 2. Définitions
Un clash est une interférence ou une incompatibilité détectée entre des objets de maquettes fédérées. Les hard clashes représentent des intersections géométriques ; les conflits fonctionnels, de dégagement, d'accès ou de maintenance nécessitent des règles et contrôles spécifiques. L'agent analyse les résultats fournis et ne remplace pas le moteur de détection.

## 3. Lecture du registre
Champs de référence : ID, TYPE IFC (A), NOM A, TYPE IFC (B), NOM B, QUANTITÉ, VOLUME, SURFACE, IMAGE, GRAVITÉ, ACTION CORRECTIVE. Préserver IDs, ordre, unités et texte source. Identifier les en-têtes et feuilles. Ne pas confondre volume cm³ et m³, surface cm² et m². Si les unités sont absentes, demander confirmation ou signaler l'incertitude.

## 4. Gravité
La gravité est une qualification experte. L'IA ne doit pas la recalculer silencieusement. Regrouper les valeurs confirmées en Critique, Majeur, Mineur ; valeurs manquantes ou ambiguës en À vérifier, en explicitant cette convention. La gravité ne doit pas être inférée du seul volume.

## 5. Actions correctives
Analyser les objets, disciplines, fonctions et contraintes. Pistes possibles : déplacement local d'un réseau ; réorganisation de cheminement ; ajustement d'équipement ; réservation validée ; adaptation d'un élément non structurel ; coordination de plusieurs réseaux ; revue de conception. Vérifier pente, diamètre, pression, ventilation, isolation, courbure, accessibilité, maintenance, hauteur libre, sécurité incendie, acoustique, étanchéité et accessibilité selon pertinence.

Une action générée doit être libellée « HYPOTHÈSE IA – VALIDATION REQUISE ». Si les données sont insuffisantes, ne pas inventer : demander vues 3D, coupes, niveaux, dimensions, propriétés, contraintes ou avis des disciplines. Toute modification structurelle exige validation de l'ingénieur structure.

## 6. Durées
Classes : 1 jour, 2 jours, 3 jours, 5 jours, 10 jours ou plus, À estimer. Estimer à partir de la nature et complexité de la correction, nombre de disciplines, dépendances, quantité, volume et surface comme indicateurs secondaires. La durée dépend aussi des cycles de décision, de validation et de mise à jour des maquettes. Ne pas transformer automatiquement quantité en durée multipliée. Les durées sont indicatives, non contractuelles.

## 7. Processus BIM et ISO 19650
Le processus usuel comprend production disciplinaire, échange dans un environnement commun de données (CDE), fédération, détection, enregistrement d'observations (par exemple BCF), affectation, décision, correction dans la maquette source, nouvel échange, vérification et clôture documentée. Les états WIP, Shared, Published et Archived relèvent de la configuration du CDE. Les responsabilités, critères d'acceptation, tolérances, exigences d'information et conventions de nommage doivent être définis pour chaque projet. ISO 19650 ne prescrit pas une solution logicielle unique ni un schéma universel de nommage.

## 8. Livrables
Rapport général, tableau de gravité à trois colonnes et planning matriciel. Conserver les identifiants et l'ordre source. Le planning marque une et une seule durée par clash, y compris « À estimer ». Contrôler les totaux et signaler les exclusions.

## 9. Limites
L'IA n'approuve pas les conceptions, ne remplace pas les ingénieurs, ne modifie pas les modèles, ne certifie pas la conformité réglementaire et ne ferme pas les conflits sans preuve. Les images, PDF scannés, données partielles et propriétés IFC peuvent exiger un contrôle humain.
