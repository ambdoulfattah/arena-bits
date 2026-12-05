"""Accès à la base resqflow.

Aucun cache : chaque requête ouvre une connexion fraîche, de sorte que les
ajouts et blocages faits par le jury dans la base sont visibles au prochain
rafraîchissement. Une erreur de connexion est retentée une fois (reconnexion
automatique).
"""
import os
import time

import mysql.connector
from dotenv import load_dotenv

load_dotenv()

_CONFIG = {
    "host": os.getenv("DB_HOST", "127.0.0.1"),
    "port": int(os.getenv("DB_PORT", "3306")),
    "database": os.getenv("DB_NAME", "resqflow"),
    "user": os.getenv("DB_USER", "resq"),
    "password": os.getenv("DB_PASSWORD", ""),
    "charset": "utf8mb4",
}


def _connect(retries: int = 2):
    last_error = None
    for attempt in range(retries):
        try:
            return mysql.connector.connect(**_CONFIG)
        except mysql.connector.Error as err:
            last_error = err
            time.sleep(0.5 * (attempt + 1))
    raise last_error


def _query(sql: str, params: tuple = ()) -> list[dict]:
    """Exécute une requête SELECT et renvoie une liste de dictionnaires."""
    conn = _connect()
    try:
        cur = conn.cursor(dictionary=True)
        cur.execute(sql, params)
        return cur.fetchall()
    finally:
        conn.close()


def get_quartiers() -> list[dict]:
    return _query("SELECT id, nom, latitude, longitude FROM quartiers ORDER BY id")


def get_routes() -> list[dict]:
    return _query(
        "SELECT id, quartier_a_id, quartier_b_id, temps_minutes, etat FROM routes ORDER BY id"
    )


def get_equipes() -> list[dict]:
    return _query("SELECT id, nom, type, quartier_id, statut FROM equipes ORDER BY id")


def get_incidents() -> list[dict]:
    return _query(
        "SELECT id, type, description, quartier_id, nb_victimes, gravite, statut, "
        "date_signalement FROM incidents ORDER BY id"
    )


def get_incidents_a_traiter() -> list[dict]:
    """Incidents à traiter : statut 'nouveau' ou 'en_cours'. Pas de filtre par date."""
    return _query(
        "SELECT id, type, description, quartier_id, nb_victimes, gravite, statut, "
        "date_signalement FROM incidents WHERE statut IN ('nouveau', 'en_cours') ORDER BY id"
    )


def get_enum_values(table: str, column: str) -> list[str]:
    """Valeurs autorisées d'une colonne ENUM, lues dans information_schema."""
    rows = _query(
        "SELECT COLUMN_TYPE FROM information_schema.COLUMNS "
        "WHERE TABLE_SCHEMA = %s AND TABLE_NAME = %s AND COLUMN_NAME = %s",
        (_CONFIG["database"], table, column),
    )
    if not rows:
        return []
    # COLUMN_TYPE ressemble à : enum('accident','incendie',...)
    contenu = rows[0]["COLUMN_TYPE"][len("enum("):-1]
    return [v.strip().strip("'") for v in contenu.split(",")]


def insert_incident(type_incident: str, quartier_id: int, nb_victimes: int, description: str | None) -> int:
    """Insère un incident (statut 'nouveau', gravité NULL, date = maintenant). Requête paramétrée.

    Renvoie l'identifiant créé. Lève une exception en cas d'erreur (géré par l'appelant).
    """
    conn = _connect()
    try:
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO incidents (type, description, quartier_id, nb_victimes, gravite, statut, date_signalement) "
            "VALUES (%s, %s, %s, %s, NULL, 'nouveau', NOW())",
            (type_incident, description or None, int(quartier_id), int(nb_victimes)),
        )
        conn.commit()
        return cur.lastrowid
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def get_affectations() -> list[dict]:
    return _query(
        "SELECT id, incident_id, equipe_id, date_affectation, date_arrivee, date_fin "
        "FROM affectations ORDER BY id"
    )
