# ResQFlow – prochaines étapes

Classement par priorité, à partir de l'état réel du code. Chaque étape indique ce qui existe déjà et ce qui manque.

## 1. Bouton de validation des propositions

- **Manque** : aujourd'hui, les propositions s'affichent mais ne sont jamais enregistrées (`affectations` reste vide, et `app.py` ne fait aucune écriture hors du formulaire de signalement).
- **À faire** : un bouton « Valider » par proposition qui insère dans `affectations` et passe l'équipe à `en_route`, dans une même transaction. Vérifier qu'une équipe déjà affectée ne peut pas être validée deux fois.
- **Pourquoi en premier** : sans cela, le tableau de bord ne sert qu'à montrer des propositions.

## 2. Réaffectation automatique

- **Existe** : `affectation.proposer_toutes` recalcule tout à chaque rafraîchissement, sans mémoire.
- **Manque** : quand une équipe se libère ou qu'un incident est résolu, rien ne se passe ; il n'existe pas de statut « résolu » dans l'interface.
- **Dépend de** : l'étape 1 (il faut un état enregistré à réaffecter).

## 3. Gravité par IA plus rapide

- **Existe** : appel Ollama par incident, délai de 4 s, cache en mémoire, repli sur la règle.
- **Problème** : environ 26 s de blocage à la première activation pour 6 incidents, car les appels sont séquentiels.
- **À faire** : appels en parallèle, ou calcul en arrière-plan avec affichage de la règle en attendant ; garder le modèle chargé ; décider si un échec doit expirer au bout d'un temps.

## 4. Page administrateur

- **Manque** : aucune page de gestion. Les équipes, les routes et les quartiers se modifient seulement en SQL.
- **À faire** : une page pour changer le statut des équipes et l'état des routes, avec les mêmes contrôles que le formulaire.
- **Dépend de** : l'étape 5 pour restreindre l'accès.

## 5. Authentification

- **Manque** : aucune. Quiconque accède au port 8501 voit et peut signaler des incidents.
- **À faire** : connexion des opérateurs et d'un administrateur, avec des rôles distincts (lecture, signalement, administration). Ne pas stocker de mot de passe en clair dans le code.
- **Obligatoire avant** : la mise en ligne (étape 9).

## 6. Incidents multi-services

- **Existe** : un incident reçoit une seule équipe, par la table de correspondance (`affectation.CORRESPONDANCE`).
- **Manque** : un incident grave (par exemple accident avec incendie) demande souvent plusieurs services en même temps.
- **À faire** : un incident peut demander plusieurs équipes ; définir la règle de répartition (un service par type demandé).
- **Dépend de** : l'étape 1.

## 7. Temps de trajet dynamiques

- **Existe** : les temps viennent de `routes.temps_minutes` ; un état `ralentie` multiplie par 2, `bloquee` exclut.
- **Manque** : aucune mise à jour automatique des temps ; les coefficients (×2) sont fixes.
- **À faire** : une source de temps mise à jour (saisie par l'administrateur, puis éventuellement un service externe) ; rendre le coefficient paramétrable.
- **Dépend de** : l'étape 4.

## 8. Carte des zones à risque

- **Existe** : carte Folium avec marqueurs de quartiers, incidents colorés par gravité, équipes, routes colorées.
- **Manque** : aucune agrégation par zone ; la carte ne montre pas de densité.
- **À faire** : calcul d'un niveau de risque par quartier (gravités ouvertes, victimes) et affichage en couches.

## 9. Mise en ligne

- **Manque** : l'application ne tourne qu'en local, avec une base XAMPP et des identifiants en `.env`.
- **À faire** : base MySQL hébergée, secrets hors du code, HTTPS, sauvegardes automatiques, journalisation des connexions.
- **Obligatoire avant** : l'authentification (étape 5) et la validation des propositions (étape 1).
