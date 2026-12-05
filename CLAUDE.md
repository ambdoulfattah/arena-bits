# ResQFlow – contexte pour Claude Code

## But du projet

MVP de coordination des interventions d'urgence, réalisé pour la compétition ENSA Khouribga (« Arena BITS »). L'application classe les incidents par gravité, propose pour chacun l'équipe disponible la plus proche, et tient compte des routes ralenties ou bloquées. **Elle ne modifie jamais la base** : les affectations sont seulement proposées à l'écran. Les données sont simulées.

## Stack

- **Base** : MySQL / MariaDB via XAMPP, `127.0.0.1:3306`, base `resqflow`, utilisateur applicatif `resq` (droits sur `resqflow.*`, mot de passe dans `.env`).
- **Python 3.13** dans `.venv` : mysql-connector-python, python-dotenv, networkx (Dijkstra), pandas, folium + streamlit-folium, streamlit, requests.
- **Interface** : Streamlit (`app.py`), rafraîchissement toutes les 5 secondes.
- **IA locale facultative** : Ollama, modèle `gemma2:2b`, sur `http://localhost:11434`. Interrupteur « Utiliser l'IA » désactivé par défaut.

## Comment démarrer

1. Ouvrir le panneau de contrôle XAMPP et démarrer **MySQL** (Apache n'est pas requis par l'application ; il sert seulement à phpMyAdmin).
2. Depuis `C:\arena-bits` :

   ```
   .venv\Scripts\python.exe -m streamlit run app.py
   ```

3. Ouvrir `http://localhost:8501`.

Pour l'IA (facultatif) : démarrer Ollama, puis activer l'interrupteur dans la barre latérale.

Client MySQL (root sans mot de passe, en local) :

```
& "C:\xampp\mysql\bin\mysql.exe" -h 127.0.0.1 -P 3306 -u root --default-character-set=utf8mb4 resqflow -e "REQUÊTE"
```

## Règles à respecter

- **Ne jamais réimporter `data/resqflow_schema.sql`** : il contient `DROP DATABASE` et effacerait toute la base.
- **Ne pas modifier les données de départ** (quartiers, routes, équipes, incidents de référence). Les tests se font avec les scripts `scenarios_test.sql` (à exécuter manuellement, bloc par bloc) et se remettent à zéro avec `reset.sql`.
- **Aucun cache de données** : la base est relue à chaque rafraîchissement (toutes les 5 secondes). Seule exception : le cache IA en mémoire, par identifiant d'incident (`priorite.py`).
- Ne pas écrire dans la table `affectations` : elle n'est jamais alimentée par l'application.
- Les sauvegardes dans `data/` sont versionnées : ne pas les écraser.
- Le fichier `.env` n'est pas versionné : ne pas y écrire de secrets ailleurs.

## Structure des fichiers

| Fichier | Rôle |
|---|---|
| `app.py` | Tableau de bord Streamlit : incidents, équipes, propositions, carte, formulaire de signalement |
| `db.py` | Accès MySQL : lectures, insertion d'un incident (requête paramétrée) |
| `priorite.py` | Gravité : base, IA (facultative) ou règle de score ; explication |
| `itineraire.py` | Graphe networkx à partir de `routes`, plus court chemin, temps depuis un quartier |
| `affectation.py` | Table de correspondance, choix de l'équipe, ordre de priorité, attribution sans doublon |
| `test_db.py` | Test de connexion à la base |
| `test_ollama.py` | Test d'appel à Ollama (variable `MODEL` en haut du fichier) |
| `reset.sql` | Remise à l'état initial (routes, statuts d'équipes, incidents id ≥ 9000, compteur) |
| `scenarios_test.sql` | Scénarios A à D avec blocs d'annulation (à exécuter manuellement) |
| `data/` | Schéma, données de départ, sauvegardes |
| `README.md` | Présentation, règles de gravité et d'affectation, IA, limites |
| `DEMO.md` | Déroulé de démonstration pas à pas avec les commandes d'annulation |
| `requirements.txt` | Dépendances Python figées (`pip freeze`) |

## État actuel

**Ce qui fonctionne** (vérifié par tests, sans navigateur) :
- connexion à la base, lecture des incidents, équipes, routes, quartiers ;
- gravité : valeur de la base si elle existe, sinon score (type + victimes + mots-clés) ;
- affectation par type puis plus court trajet, sans proposer une même équipe à deux incidents ; ordre gravité, victimes, date ;
- routes ralenties (temps × 2) et bloquées (exclues) ;
- formulaire de signalement dans la barre latérale (requête paramétrée, statut `nouveau`, gravité NULL) ;
- carte Folium avec popups, interrupteur IA avec repli sur la règle si Ollama ne répond pas ;
- scénarios A à D et `reset.sql` testés.

**Limites connues** :
- les propositions ne sont **pas enregistrées** : pas de bouton de validation, la table `affectations` reste vide ;
- **pas d'authentification** : l'interface est ouverte à quiconque accède au port 8501 ;
- **temps de trajet statiques** : les minutes viennent de la table `routes`, sans trafic en temps réel ;
- **IA lente au premier calcul** : environ 4 s par incident, soit environ 26 s pour 6 incidents ; un échec reste en cache jusqu'au redémarrage de l'application ;
- données simulées, pas de validation par un jury.

**État de la base à la mise en pause (5 décembre 2026)** : la base de départ compte 24 incidents. Cinq incidents de test (ids 25 à 29, créés via le formulaire) étaient encore présents et ouverts. Avant toute démonstration, les retirer après confirmation, puis vérifier 24 incidents et les ids 1 à 6 à traiter.
