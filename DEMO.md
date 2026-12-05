# Déroulé de démo – ResQFlow

## Avant de commencer

Vérifications (aucune modification) :

- MySQL (XAMPP) écoute sur `127.0.0.1:3306`.
- Application : `.venv\Scripts\python.exe -m streamlit run app.py`, puis `http://localhost:8501`.
- Base de départ : 24 incidents, incidents à traiter = ids 1 à 6, 21 routes (20 normales, 1 ralentie), 12 équipes (10 disponibles, 1 en_route, 1 indisponible).
- L'interrupteur « Utiliser l'IA » reste **désactivé** pendant la démo : la règle de score suffit et ne dépend pas d'Ollama. Si vous voulez le montrer, activez-le avant la démo : la première activation prend environ 26 secondes.

Toutes les commandes SQL utilisent le client MySQL de XAMPP, en root sans mot de passe, sur la base `resqflow` :

```
& "C:\xampp\mysql\bin\mysql.exe" -h 127.0.0.1 -P 3306 -u root --default-character-set=utf8mb4 resqflow -e "REQUÊTE"
```

## Étape 1 – Tableau de bord de départ

- **Commande** : aucune modification. Vérification :

  ```
  & "C:\xampp\mysql\bin\mysql.exe" -h 127.0.0.1 -P 3306 -u root --default-character-set=utf8mb4 resqflow -e "SELECT GROUP_CONCAT(id ORDER BY id) AS a_traiter FROM incidents WHERE statut IN ('nouveau','en_cours');"
  ```

- **À voir** : la liste « Incidents à traiter » contient 6 incidents (1 à 6). Gravités : 1, 3 et 5 en **elevee** ; 2, 4 et 6 en **moyenne**. Propositions :
  - #1 : Ambulance A1, 4 min
  - #3 : Ambulance A3, 6 min
  - #5 : Ambulance A2, 11 min
  - #2 : Pompiers P2, 0 min
  - #4 : Police B3, 6 min
  - #6 : Pompiers P1, 0 min
- **Annulation** : rien à annuler.

## Étape 2 – Incident critique ajouté via le formulaire

- **Action** : dans la barre latérale, « Signaler un incident » :
  - Type : `accident`
  - Quartier : `Centre-ville`
  - Nombre de victimes : `5`
  - Description : `Collision en chaîne, passagers coincés, plusieurs inconscients, fumée et fuite de gaz`
  - Cliquer sur **Enregistrer**.
- **Commande de contrôle** (optionnelle, après l'enregistrement) :

  ```
  & "C:\xampp\mysql\bin\mysql.exe" -h 127.0.0.1 -P 3306 -u root --default-character-set=utf8mb4 resqflow -e "SELECT id, type, quartier_id, nb_victimes, gravite, statut FROM incidents WHERE id >= 25;"
  ```

  Attendu : une ligne, `id = 26`, `gravite = NULL`, `statut = nouveau`.
- **À voir** : le message « Incident enregistré (n°26) ». Au rafraîchissement suivant (moins de 5 secondes), l'incident apparaît **en tête** :
  - gravité **critique** (score 14, source « règle ») ;
  - Ambulance A1, 5 min, trajet Hôpital > Centre-ville.
  Les autres incidents sont décalés d'un rang (1/7 à 7/7) et l'ambulance A1 n'est plus disponible pour eux.
- **Annulation** :

  ```
  & "C:\xampp\mysql\bin\mysql.exe" -h 127.0.0.1 -P 3306 -u root --default-character-set=utf8mb4 resqflow -e "DELETE FROM incidents WHERE id >= 25; ALTER TABLE incidents AUTO_INCREMENT = 25;"
  ```

## Étape 3 – Scénario B : route bloquée

- **Action** :

  ```
  & "C:\xampp\mysql\bin\mysql.exe" -h 127.0.0.1 -P 3306 -u root --default-character-set=utf8mb4 resqflow -e "UPDATE routes SET etat = 'bloquee' WHERE id = 13;"
  ```

  La route 13 est Hôpital – Quartier Sud (4 min en temps normal).
- **À voir** (après le rafraîchissement, sans l'incident critique de l'étape 2, qui a été annulé) :
  - sur la carte, la route Hôpital – Quartier Sud est **rouge en pointillés** ;
  - l'incident #1 (Quartier Sud) reçoit toujours **Ambulance A1, 11 min**, par Hôpital > Centre-ville > Quartier Sud, au lieu de 4 min ;
  - les autres propositions ne changent pas.
  - Si l'incident critique de l'étape 2 est encore présent, l'incident #1 reçoit **Ambulance A2, 11 min**, et le critique garde A1.
- **Annulation** :

  ```
  & "C:\xampp\mysql\bin\mysql.exe" -h 127.0.0.1 -P 3306 -u root --default-character-set=utf8mb4 resqflow -e "UPDATE routes SET etat = 'normale' WHERE id = 13;"
  ```

## Étape 4 – Scénario D : plus d'ambulance disponible

- **Action** :

  ```
  & "C:\xampp\mysql\bin\mysql.exe" -h 127.0.0.1 -P 3306 -u root --default-character-set=utf8mb4 resqflow -e "UPDATE equipes SET statut = 'indisponible' WHERE id IN (1, 2, 3);"
  ```

  Ambulance A4 était déjà indisponible.
- **À voir** (mode pas à pas : base de départ, sans incident critique ni route bloquée) :
  - l'incident #1 (Quartier Sud) reçoit **Police B2, 0 min** (« Premier choix ambulance indisponible ») ;
  - l'incident #3 (malaise, ambulance seule possible) affiche **« Aucune équipe disponible pour cet incident : aucune équipe « ambulance » disponible »** ;
  - l'incident #5 reçoit **Police B1, 6 min**, par Centre-ville > Quartier Ouest ;
  - l'incident #2 garde **Pompiers P2, 0 min** ; l'incident #4 reçoit **Police B3, 6 min** ; l'incident #6 garde **Pompiers P1, 0 min**.
  - Mode enchaîné (étapes 2 et 3 encore actives) : le critique #26 reçoit **Police B1, 0 min**, l'incident #1 **Police B2, 0 min**, l'incident #5 **Police B3, 12 min**, et l'incident #4 affiche **« Aucune équipe disponible (déjà proposées aux incidents plus graves) »**.
- **Annulation** :

  ```
  & "C:\xampp\mysql\bin\mysql.exe" -h 127.0.0.1 -P 3306 -u root --default-character-set=utf8mb4 resqflow -e "UPDATE equipes SET statut = 'disponible' WHERE id IN (1, 2, 3);"
  ```

## Étape 5 – Annulation complète

Remet la base à l'état de départ : suppression de l'incident du formulaire, puis `reset.sql` (routes et statuts d'équipes à leur état d'origine, incidents de test id ≥ 9000 supprimés, compteur d'identifiants recalculé).

```
& "C:\xampp\mysql\bin\mysql.exe" -h 127.0.0.1 -P 3306 -u root --default-character-set=utf8mb4 resqflow -e "DELETE FROM incidents WHERE id >= 25;"
cmd /c "`"C:\xampp\mysql\bin\mysql.exe`" -h 127.0.0.1 -P 3306 -u root --default-character-set=utf8mb4 resqflow < reset.sql"
```

Vérification :

```
& "C:\xampp\mysql\bin\mysql.exe" -h 127.0.0.1 -P 3306 -u root --default-character-set=utf8mb4 resqflow -e "SELECT COUNT(*) AS incidents FROM incidents; SELECT etat, COUNT(*) AS n FROM routes GROUP BY etat; SELECT statut, COUNT(*) AS n FROM equipes GROUP BY statut;"
```

Attendu : 24 incidents ; routes 20 normales et 1 ralentie ; équipes 10 disponibles, 1 en_route, 1 indisponible.

## Points d'attention

- Deux façons de faire la démo, avec des attendus différents :
  - **Enchaînée** (étapes 2, 3, 4 sans annulation entre elles) : les attendus des étapes 3 et 4 ci-dessus supposent que l'incident critique de l'étape 2 est encore là.
  - **Pas à pas** (chaque étape annulée avant la suivante) : chaque étape est vue seule, sur la base de départ. Les attendus de l'étape 3 ci-dessus sont ceux de ce mode.
- Le compteur d'identifiants peut être à 26 (au lieu de 25) à cause de tests précédents. Le formulaire attribue alors l'identifiant 26 : les résultats ci-dessus restent valables, seul le numéro change. Le `DELETE … id >= 25` de l'étape 2 et de l'étape 5 supprime bien cet incident.
- Les données sont simulées.
