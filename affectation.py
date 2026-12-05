"""Proposition d'équipe pour un incident. Ne modifie JAMAIS la table affectations.

Règle : on parcourt les types d'équipe autorisés pour l'incident, dans l'ordre
ci-dessous. Pour le premier type qui a au moins une équipe DISPONIBLE pouvant
atteindre le quartier de l'incident, on propose l'équipe au plus court trajet.
"""
import itineraire

# ---- Table de correspondance : type d'incident -> types d'équipe (par ordre de préférence)
CORRESPONDANCE = {
    "accident": ["ambulance", "police"],
    "incendie": ["pompiers", "ambulance"],
    "malaise": ["ambulance"],
    "catastrophe_naturelle": ["protection_civile", "pompiers", "ambulance"],
    "autre": ["police"],
}


def proposer(incident: dict, equipes: list[dict], graphe, quartiers: dict[int, str]) -> dict:
    """Renvoie un dict :
    - equipe : l'équipe proposée, ou None
    - itineraire : {'chemin': [...], 'minutes': float} ou None
    - explication : une phrase expliquant la proposition (ou l'absence de proposition)
    """
    types = CORRESPONDANCE.get(incident.get("type"), [])
    if not types:
        return {
            "equipe": None,
            "itineraire": None,
            "explication": f"Aucun type d'équipe défini pour l'incident « {incident.get('type')} ».",
        }

    distances = itineraire.temps_depuis(graphe, incident["quartier_id"])
    raisons = []

    for rang, type_equipe in enumerate(types):
        disponibles = [
            e for e in equipes if e["type"] == type_equipe and e["statut"] == "disponible"
        ]
        if not disponibles:
            raisons.append(f"aucune équipe « {type_equipe} » disponible")
            continue

        atteignables = [e for e in disponibles if int(e["quartier_id"]) in distances]
        if not atteignables:
            raisons.append(f"aucune équipe « {type_equipe} » disponible ne peut atteindre le quartier")
            continue

        choisie = min(atteignables, key=lambda e: distances[int(e["quartier_id"])])
        itin = itineraire.plus_court_chemin(
            graphe, quartiers, choisie["quartier_id"], incident["quartier_id"]
        )
        minutes = distances[int(choisie["quartier_id"])]

        phrase = f"{choisie['nom']} ({type_equipe}) : {minutes:.0f} min de trajet"
        if rang > 0:
            phrase = (
                f"Premier choix {types[0]} indisponible ({'; '.join(raisons)}) : "
                + phrase
            )
        return {"equipe": choisie, "itineraire": itin, "explication": phrase + "."}

    return {
        "equipe": None,
        "itineraire": None,
        "explication": "Aucune équipe disponible pour cet incident : "
        + "; ".join(raisons)
        + ".",
    }
