/*M!999999\- enable the sandbox mode */ 
-- MariaDB dump 10.19  Distrib 10.11.19-MariaDB, for Win64 (AMD64)
--
-- Host: 127.0.0.1    Database: resqflow
-- ------------------------------------------------------
-- Server version	10.11.19-MariaDB

/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;
/*!40103 SET @OLD_TIME_ZONE=@@TIME_ZONE */;
/*!40103 SET TIME_ZONE='+00:00' */;
/*!40014 SET @OLD_UNIQUE_CHECKS=@@UNIQUE_CHECKS, UNIQUE_CHECKS=0 */;
/*!40014 SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0 */;
/*!40101 SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_AUTO_VALUE_ON_ZERO' */;
/*!40111 SET @OLD_SQL_NOTES=@@SQL_NOTES, SQL_NOTES=0 */;

--
-- Table structure for table `affectations`
--

DROP TABLE IF EXISTS `affectations`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `affectations` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `incident_id` int(11) NOT NULL,
  `equipe_id` int(11) NOT NULL,
  `date_affectation` datetime NOT NULL,
  `date_arrivee` datetime DEFAULT NULL,
  `date_fin` datetime DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `incident_id` (`incident_id`),
  KEY `equipe_id` (`equipe_id`),
  CONSTRAINT `affectations_ibfk_1` FOREIGN KEY (`incident_id`) REFERENCES `incidents` (`id`),
  CONSTRAINT `affectations_ibfk_2` FOREIGN KEY (`equipe_id`) REFERENCES `equipes` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=11 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `affectations`
--

LOCK TABLES `affectations` WRITE;
/*!40000 ALTER TABLE `affectations` DISABLE KEYS */;
INSERT INTO `affectations` VALUES
(1,7,12,'2026-11-02 08:22:00','2026-11-02 08:30:00','2026-11-02 09:00:00'),
(2,8,1,'2026-11-05 17:46:00','2026-11-05 18:00:00','2026-11-05 19:10:00'),
(3,8,6,'2026-11-05 17:46:00','2026-11-05 17:53:00','2026-11-05 19:30:00'),
(4,9,6,'2026-11-06 14:11:00','2026-11-06 14:13:00','2026-11-06 15:00:00'),
(5,10,2,'2026-11-07 10:32:00','2026-11-07 10:37:00','2026-11-07 11:10:00'),
(6,11,1,'2026-11-09 18:06:00','2026-11-09 18:16:00','2026-11-09 18:50:00'),
(7,13,2,'2026-11-12 12:16:00','2026-11-12 12:22:00','2026-11-12 12:55:00'),
(8,14,11,'2026-11-14 21:05:00','2026-11-14 21:20:00','2026-11-15 01:00:00'),
(9,20,1,'2026-11-23 07:41:00','2026-11-23 07:46:00','2026-11-23 09:00:00'),
(10,20,9,'2026-11-23 07:41:00','2026-11-23 07:42:00','2026-11-23 09:30:00');
/*!40000 ALTER TABLE `affectations` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `equipes`
--

DROP TABLE IF EXISTS `equipes`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `equipes` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `nom` varchar(100) NOT NULL,
  `type` enum('ambulance','pompiers','police','protection_civile') NOT NULL,
  `quartier_id` int(11) NOT NULL,
  `statut` enum('disponible','en_route','sur_place','indisponible') NOT NULL DEFAULT 'disponible',
  PRIMARY KEY (`id`),
  KEY `quartier_id` (`quartier_id`),
  CONSTRAINT `equipes_ibfk_1` FOREIGN KEY (`quartier_id`) REFERENCES `quartiers` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=13 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `equipes`
--

LOCK TABLES `equipes` WRITE;
/*!40000 ALTER TABLE `equipes` DISABLE KEYS */;
INSERT INTO `equipes` VALUES
(1,'Ambulance A1','ambulance',4,'disponible'),
(2,'Ambulance A2','ambulance',4,'disponible'),
(3,'Ambulance A3','ambulance',6,'disponible'),
(4,'Ambulance A4','ambulance',8,'indisponible'),
(5,'Pompiers P1','pompiers',1,'disponible'),
(6,'Pompiers P2','pompiers',5,'disponible'),
(7,'Pompiers P3','pompiers',9,'en_route'),
(8,'Police B1','police',1,'disponible'),
(9,'Police B2','police',7,'disponible'),
(10,'Police B3','police',3,'disponible'),
(11,'Protection civile C1','protection_civile',2,'disponible'),
(12,'Protection civile C2','protection_civile',10,'disponible');
/*!40000 ALTER TABLE `equipes` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `incidents`
--

DROP TABLE IF EXISTS `incidents`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `incidents` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `type` enum('accident','incendie','malaise','catastrophe_naturelle','autre') NOT NULL,
  `description` text DEFAULT NULL,
  `quartier_id` int(11) NOT NULL,
  `nb_victimes` int(11) NOT NULL DEFAULT 0,
  `gravite` enum('faible','moyenne','elevee','critique') DEFAULT NULL,
  `statut` enum('nouveau','en_cours','resolu') NOT NULL DEFAULT 'nouveau',
  `date_signalement` datetime NOT NULL,
  PRIMARY KEY (`id`),
  KEY `quartier_id` (`quartier_id`),
  CONSTRAINT `incidents_ibfk_1` FOREIGN KEY (`quartier_id`) REFERENCES `quartiers` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=30 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `incidents`
--

LOCK TABLES `incidents` WRITE;
/*!40000 ALTER TABLE `incidents` DISABLE KEYS */;
INSERT INTO `incidents` VALUES
(1,'accident','Collision entre deux voitures au rond-point, un conducteur coincé',7,2,NULL,'nouveau','2026-12-10 09:05:00'),
(2,'incendie','Fumée noire sortant d\'un entrepôt',5,0,NULL,'nouveau','2026-12-10 09:08:00'),
(3,'malaise','Étudiant inconscient dans l\'amphithéâtre',3,1,NULL,'nouveau','2026-12-10 09:10:00'),
(4,'autre','Fuite de gaz signalée dans un immeuble',6,0,NULL,'nouveau','2026-12-10 09:12:00'),
(5,'accident','Moto renversée, blessé léger au bras',9,1,NULL,'nouveau','2026-12-10 09:15:00'),
(6,'incendie','Feu de poubelle près du marché',1,0,NULL,'nouveau','2026-12-10 09:16:00'),
(7,'accident','Accrochage sans blessé grave',10,1,'moyenne','resolu','2026-11-02 08:20:00'),
(8,'accident','Camion renversé sur la route nationale',10,3,'critique','resolu','2026-11-05 17:45:00'),
(9,'incendie','Départ de feu dans un atelier',5,0,'elevee','resolu','2026-11-06 14:10:00'),
(10,'malaise','Personne âgée tombée à domicile',7,1,'moyenne','resolu','2026-11-07 10:30:00'),
(11,'accident','Piéton percuté devant la gare',2,1,'elevee','resolu','2026-11-09 18:05:00'),
(12,'incendie','Feu de broussailles',9,0,'faible','resolu','2026-11-11 15:40:00'),
(13,'malaise','Malaise cardiaque dans un café',1,1,'critique','resolu','2026-11-12 12:15:00'),
(14,'catastrophe_naturelle','Inondation d\'une rue après orage',7,0,'elevee','resolu','2026-11-14 21:00:00'),
(15,'accident','Collision au carrefour principal',1,2,'elevee','resolu','2026-11-15 08:10:00'),
(16,'autre','Fuite de gaz dans un restaurant',1,0,'elevee','resolu','2026-11-16 13:25:00'),
(17,'accident','Sortie de route, conducteur blessé',10,1,'elevee','resolu','2026-11-18 22:50:00'),
(18,'malaise','Crise d\'asthme à la résidence universitaire',3,1,'moyenne','resolu','2026-11-19 07:55:00'),
(19,'incendie','Incendie de véhicule sur parking',2,0,'moyenne','resolu','2026-11-21 19:30:00'),
(20,'accident','Bus scolaire impliqué dans un accrochage',7,5,'critique','resolu','2026-11-23 07:40:00'),
(21,'malaise','Évanouissement au marché',1,1,'faible','resolu','2026-11-24 11:05:00'),
(22,'accident','Accrochage entre deux camions',5,0,'faible','resolu','2026-11-26 16:20:00'),
(23,'incendie','Feu de cuisine dans un appartement',6,2,'elevee','resolu','2026-11-28 20:15:00'),
(24,'accident','Moto contre voiture',10,2,'elevee','resolu','2026-11-30 18:35:00'),
(25,'incendie',NULL,5,2,NULL,'nouveau','2026-12-05 14:21:51'),
(26,'incendie',NULL,5,0,NULL,'nouveau','2026-12-05 14:23:31'),
(27,'incendie','c\'est pas grand chose',5,0,NULL,'nouveau','2026-12-05 14:24:54'),
(28,'incendie','c\'est pas grand chose',5,0,NULL,'nouveau','2026-12-05 14:25:02'),
(29,'incendie','bfdt',2,8,NULL,'nouveau','2026-12-05 14:48:24');
/*!40000 ALTER TABLE `incidents` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `quartiers`
--

DROP TABLE IF EXISTS `quartiers`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `quartiers` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `nom` varchar(100) NOT NULL,
  `latitude` decimal(9,6) NOT NULL,
  `longitude` decimal(9,6) NOT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=11 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `quartiers`
--

LOCK TABLES `quartiers` WRITE;
/*!40000 ALTER TABLE `quartiers` DISABLE KEYS */;
INSERT INTO `quartiers` VALUES
(1,'Centre-ville',32.881100,-6.906300),
(2,'Gare',32.886200,-6.915000),
(3,'Quartier universitaire',32.893000,-6.895000),
(4,'Hôpital',32.876000,-6.897000),
(5,'Zone industrielle',32.895000,-6.930000),
(6,'Quartier Nord',32.899000,-6.908000),
(7,'Quartier Sud',32.868000,-6.905000),
(8,'Quartier Est',32.884000,-6.885000),
(9,'Quartier Ouest',32.880000,-6.925000),
(10,'Entrée de ville (RN)',32.870000,-6.940000);
/*!40000 ALTER TABLE `quartiers` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `routes`
--

DROP TABLE IF EXISTS `routes`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `routes` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `quartier_a_id` int(11) NOT NULL,
  `quartier_b_id` int(11) NOT NULL,
  `temps_minutes` int(11) NOT NULL,
  `etat` enum('normale','ralentie','bloquee') NOT NULL DEFAULT 'normale',
  PRIMARY KEY (`id`),
  KEY `quartier_a_id` (`quartier_a_id`),
  KEY `quartier_b_id` (`quartier_b_id`),
  CONSTRAINT `routes_ibfk_1` FOREIGN KEY (`quartier_a_id`) REFERENCES `quartiers` (`id`),
  CONSTRAINT `routes_ibfk_2` FOREIGN KEY (`quartier_b_id`) REFERENCES `quartiers` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=22 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `routes`
--

LOCK TABLES `routes` WRITE;
/*!40000 ALTER TABLE `routes` DISABLE KEYS */;
INSERT INTO `routes` VALUES
(1,1,2,4,'normale'),
(2,1,3,6,'normale'),
(3,1,4,5,'normale'),
(4,1,6,7,'normale'),
(5,1,7,6,'normale'),
(6,1,8,5,'normale'),
(7,1,9,6,'normale'),
(8,2,9,4,'normale'),
(9,2,5,8,'normale'),
(10,3,8,5,'normale'),
(11,3,4,7,'normale'),
(12,3,6,6,'normale'),
(13,4,7,4,'normale'),
(14,4,8,6,'normale'),
(15,5,9,6,'normale'),
(16,5,10,5,'normale'),
(17,5,6,9,'normale'),
(18,6,8,6,'ralentie'),
(19,6,9,8,'normale'),
(20,7,10,9,'normale'),
(21,9,10,6,'normale');
/*!40000 ALTER TABLE `routes` ENABLE KEYS */;
UNLOCK TABLES;
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;

-- Dump completed on 2026-12-05 23:03:03
