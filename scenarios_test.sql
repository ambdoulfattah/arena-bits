-- =====================================================================
--  ResQFlow - scénarios de test « comme le jury »
--  NE PAS LANCER DIRECTEMENT : chaque scénario s'exécute séparément,
--  puis son bloc ANNULER doit être exécuté avant le suivant
--  (ou lancer reset.sql pour tout annuler d'un coup).
--  Ne contient aucun DROP DATABASE ni CREATE DATABASE.
-- =====================================================================

USE resqflow;

-- =====================================================================
--  SCÉNARIO A : nouvel incident grave
--  Attendu : apparaît en tête de liste (gravité critique), proposition
--  d'ambulance et de police dans le quartier Centre-ville.
-- =====================================================================
-- APPLIQUER
INSERT INTO incidents (id, type, description, quartier_id, nb_victimes, gravite, statut, date_signalement)
VALUES (9001, 'accident',
        'Collision en chaîne d''un bus scolaire : passagers coincés, plusieurs inconscients, fumée et fuite de gaz',
        1, 5, NULL, 'nouveau', NOW());

-- ANNULER
DELETE FROM incidents WHERE id = 9001;
-- Restaure le compteur d'identifiants d'origine (25) sans toucher aux autres incidents.
SET @prochain := (SELECT IFNULL(MAX(id), 0) + 1 FROM incidents WHERE id < 9000);
SET @sql := CONCAT('ALTER TABLE incidents AUTO_INCREMENT = ', @prochain);
PREPARE s FROM @sql; EXECUTE s; DEALLOCATE PREPARE s;

-- =====================================================================
--  SCÉNARIO B : route bloquée sur un trajet proposé
--  Route 13 : Hôpital (4) - Quartier Sud (7), 4 min, état d'origine « normale ».
--  Elle est sur le trajet proposé pour l'accident n°1 (ambulance A1).
--  Attendu : l'application propose un détour, ou une autre équipe.
-- =====================================================================
-- APPLIQUER
UPDATE routes SET etat = 'bloquee' WHERE id = 13;

-- ANNULER (état d'origine : normale)
UPDATE routes SET etat = 'normale' WHERE id = 13;

-- =====================================================================
--  SCÉNARIO C : route ralentie
--  Route 12 : Quartier universitaire (3) - Quartier Nord (6), 6 min, état d'origine « normale ».
--  Elle est sur le trajet proposé pour le malaise n°3 (ambulance A3).
--  Attendu : le temps de trajet passe de 6 à 12 min sur la carte et la proposition.
-- =====================================================================
-- APPLIQUER
UPDATE routes SET etat = 'ralentie' WHERE id = 12;

-- ANNULER (état d'origine : normale)
UPDATE routes SET etat = 'normale' WHERE id = 12;

-- =====================================================================
--  SCÉNARIO D : toutes les ambulances indisponibles
--  Statuts d'origine : A1 disponible, A2 disponible, A3 disponible, A4 indisponible.
--  Attendu : les incidents qui demandent une ambulance proposent la police
--  ou affichent « aucune équipe disponible ».
-- =====================================================================
-- APPLIQUER
UPDATE equipes SET statut = 'indisponible' WHERE id IN (1, 2, 3);

-- ANNULER (restaure chaque statut d'origine)
UPDATE equipes SET statut = 'disponible'   WHERE id IN (1, 2, 3);
UPDATE equipes SET statut = 'indisponible' WHERE id = 4;
