-- =====================================================================
--  ResQFlow - reset : annule tous les scénarios de test
--  - supprime uniquement les incidents de test (id >= 9000) et leurs affectations ;
--  - remet toutes les routes et tous les statuts d'équipes à leur état d'origine ;
--  - remet le compteur d'identifiants des incidents à sa valeur d'origine.
--  Ne contient aucun DROP DATABASE / CREATE DATABASE / TRUNCATE.
-- =====================================================================

USE resqflow;

-- 1. Incidents de test et leurs affectations (affectations d'abord : clé étrangère)
DELETE FROM affectations WHERE incident_id >= 9000;
DELETE FROM incidents WHERE id >= 9000;

-- 2. Compteur d'identifiants des incidents : prochain id = max(id existants) + 1
SET @prochain := (SELECT IFNULL(MAX(id), 0) + 1 FROM incidents);
SET @sql := CONCAT('ALTER TABLE incidents AUTO_INCREMENT = ', @prochain);
PREPARE s FROM @sql; EXECUTE s; DEALLOCATE PREPARE s;

-- 3. Routes : toutes « normale », sauf la route 18 (Quartier Nord - Est) qui est « ralentie » d'origine
UPDATE routes SET etat = 'normale';
UPDATE routes SET etat = 'ralentie' WHERE id = 18;

-- 4. Équipes : statuts d'origine
UPDATE equipes SET statut = 'disponible'   WHERE id IN (1, 2, 3, 5, 6, 8, 9, 10, 11, 12);
UPDATE equipes SET statut = 'indisponible' WHERE id = 4;
UPDATE equipes SET statut = 'en_route'     WHERE id = 7;
