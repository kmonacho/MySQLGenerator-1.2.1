MYSQL STUDIO — VERSION INTERFACE MODERNISÉE

Fichiers modifiés :
- app.py
- widgets/theme.py
- widgets/UI.py
- widgets/table_ui.py
- widgets/form_table_ui.py
- widgets/create_table_ui.py
- widgets/column_dialog.py

Fichiers métier préservés sans aucune modification :
- database/connection.py
- database/metadata_repository.py

La structure et les signatures des méthodes des six modules UI/thème ont été vérifiées comme identiques à l'original.
Tous les fichiers Python du projet ont passé une vérification de syntaxe (compile).

Lancement depuis le dossier du projet :
    python app.py

Dépendances :
    python -m pip install -r requirements.txt

La connexion MySQL et les fonctions de persistance reposent toujours sur les modules database d'origine.
