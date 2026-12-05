# ResQFlow – Coordination des interventions d'urgence

MVP réalisé pour la compétition ENSA Khouribga. Les données sont simulées (quartiers, temps de trajet, incidents fictifs).

## Problème

Un centre d'urgence reçoit des incidents dans différents quartiers et dispose d'équipes (ambulances, pompiers, police, protection civile) réparties sur la ville. Il faut :

- classer les incidents par gravité ;
- proposer, pour chaque incident, l'équipe disponible la plus proche ;
- tenir compte des routes ralenties ou bloquées ;
- ne jamais proposer la même équipe à deux incidents.

ResQFlow affiche ces propositions dans un tableau de bord. Il ne modifie pas la base : les affectations sont seulement proposées.

## Architecture

- **Base de données** : MySQL / MariaDB (serveur XAMPP sur `127.0.0.1:3306`), base `resqflow`, cinq tables : `quartiers`, `routes`, `equipes`, `incidents`, `affectations`.
- **Logique** (Python 3.13) :
  - `db.py` : accès à la base (une connexion par requête, aucun cache des données) ;
  - `priorite.py` : gravité, bonus IA ;
  - `itineraire.py` : graphe et plus court chemin ;
  - `affectation.py` : choix des équipes.
- **Interface** : Streamlit (`app.py`), carte Folium, rafraîchissement automatique toutes les 5 secondes.
- **IA locale (facultative)** : Ollama, modèle `gemma2:2b`.

## Lancer le projet

1. Démarrer MySQL dans le panneau de contrôle XAMPP.
2. Créer la base et l'utilisateur, puis importer les données (le schéma contient `DROP DATABASE`, à n'exécuter que sur une base à recréer) :

   ```
   mysql -h 127.0.0.1 -P 3306 -u root < data/resqflow_schema.sql
   mysql -h 127.0.0.1 -P 3306 -u root < data/resqflow_data.sql
   ```

   L'utilisateur utilisé par l'application est `resq` (mot de passe défini dans `.env`), avec tous les droits sur `resqflow.*`.

3. Créer un fichier `.env` à la racine (il n'est pas versionné) :

   ```
   DB_HOST=127.0.0.1
   DB_PORT=3306
   DB_NAME=resqflow
   DB_USER=resq
   DB_PASSWORD=...
   ```

4. Installer les dépendances :

   ```
   python -m venv .venv
   .venv\Scripts\python.exe -m pip install -r requirements.txt
   ```

5. Lancer l'application :

   ```
   .venv\Scripts\python.exe -m streamlit run app.py
   ```

   Puis ouvrir `http://localhost:8501`.

Scripts de test : `test_db.py` (connexion à la base), `test_ollama.py` (appel à Ollama), `scenarios_test.sql` et `reset.sql` (scénarios de démonstration et remise à l'état initial ; à exécuter manuellement, voir les commentaires du fichier).

## Gravité

Fichier : `priorite.py`.

Si la base contient déjà une gravité, elle est utilisée telle quelle. Sinon, on calcule un score :

**score = poids du type + nombre de victimes + somme des poids des mots-clés trouvés dans la description**

Poids par type :

| Type | Poids |
|---|---|
| accident | 2 |
| incendie | 3 |
| malaise | 2 |
| catastrophe_naturelle | 4 |
| autre | 1 |

Mots-clés (recherchés en minuscules, sans accents) :

| Mot-clé | Poids |
|---|---|
| inconscient | 2 |
| coince | 2 |
| gaz | 2 |
| critique | 2 |
| fumee | 1 |
| blesse | 1 |
| renverse | 1 |
| chute | 1 |

Seuils :

| Score | Gravité |
|---|---|
| ≥ 7 | critique |
| ≥ 5 | elevee |
| ≥ 3 | moyenne |
| < 3 | faible |

## Affectation

Fichier : `affectation.py`.

Table de correspondance (par ordre de préférence) :

| Type d'incident | Types d'équipe |
|---|---|
| accident | ambulance, police |
| incendie | pompiers, ambulance |
| malaise | ambulance |
| catastrophe_naturelle | protection_civile, pompiers, ambulance |
| autre | police |

Pour un incident :

1. on prend le premier type de la liste qui a au moins une équipe **disponible** pouvant atteindre le quartier de l'incident ;
2. on propose l'équipe dont le temps de trajet est le plus court ;
3. si le premier type n'a pas d'équipe disponible, on passe au suivant et on l'explique.

Les incidents sont traités dans l'ordre : gravité décroissante, puis nombre de victimes décroissant, puis date de signalement (la plus ancienne d'abord). **Une équipe n'est proposée qu'à un seul incident.** La table `affectations` n'est jamais modifiée.

## Itinéraire

Fichier : `itineraire.py`.

- Graphe non orienté (networkx), construit à partir de la table `routes`.
- Poids d'une route : `temps_minutes`, multiplié par 2 si l'état est `ralentie`.
- Les routes `bloquee` sont exclues du graphe.
- Plus court chemin : Dijkstra. Si les quartiers ne sont pas reliés, le résultat est « aucun chemin » (affiché comme absence de proposition).

## Bonus IA (facultatif)

Fichier : `priorite.py`, interrupteur « Utiliser l'IA » dans la barre latérale (désactivé par défaut).

- Un appel à Ollama (`http://localhost:11434`, modèle `gemma2:2b`) reçoit le type, le nombre de victimes et la description, avec un prompt demandant un seul mot, une température de 0 et un délai de 4 secondes.
- La réponse n'est retenue que si, après suppression des espaces, des astérisques, du point final et de la casse, elle vaut exactement `faible`, `moyenne`, `elevee` ou `critique`. Sinon (erreur, délai dépassé, réponse inattendue), la règle de score s'applique.
- Une gravité déjà présente en base n'est jamais remplacée et l'IA n'est pas appelée.
- Le résultat est mis en cache en mémoire, par identifiant d'incident. Les échecs sont aussi mis en cache.
- Le tableau de bord indique la source de chaque gravité (`base`, `IA` ou `règle`) et le score de la règle.

**Limites**

- Un appel dure environ 4 secondes ; la première activation avec 6 incidents bloque le tableau de bord environ 26 secondes (mesure faite sur la machine du projet). Les rafraîchissements suivants utilisent le cache.
- Si Ollama est éteint, chaque incident coûte environ 2 secondes une seule fois, puis reste sur la règle.
- Un échec reste en cache jusqu'au redémarrage de l'application : si Ollama revient, il faut relancer l'application.
- Le cache est par identifiant : une description modifiée en base ne relance pas l'IA.
- Le modèle peut répondre hors des valeurs attendues (observé : « fume ») ; la réponse est alors ignorée.

## Utilisation de l'IA pendant le projet

Le projet a été développé avec **Claude Code** (assistant de développement d'Anthropic), dans une session de terminal. Claude Code a servi à écrire le code Python et les scripts SQL, à proposer les poids et seuils de la gravité et les règles d'affectation selon les consignes du projet, à lancer les tests (vérifications de l'interface Streamlit sans navigateur, requêtes sur la base, comparaisons de sauvegardes avant/après) et à rédiger ce README. Les valeurs de ce README sont celles du code au moment du commit ; elles ont été vérifiées par des tests, mais n'ont pas été validées par un jury.
