"""Proposition d'équipe pour un incident. Ne modifie JAMAIS la table affectations.

Règle : on parcourt les types d'équipe autorisés pour l'incident, dans l'ordre
ci-dessous. Pour le premier type qui a au moins une équipe DISPONIBLE pouvant
atteindre le quartier de l'incident, on propose l'équipe au plus court trajet.
"""
import itineraire
import priorite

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


def cle_priorite(incident: dict) -> tuple:
    """Ordre de traitement : gravité décroissante, puis victimes décroissantes, puis date (plus ancien d'abord)."""
    return (
        priorite.ORDRE_GRAVITE[priorite.gravite(incident)],
        -int(incident.get("nb_victimes") or 0),
        incident.get("date_signalement"),
    )


def proposer_toutes(
    incidents: list[dict], equipes: list[dict], graphe, quartiers: dict[int, str]
) -> list[tuple[dict, dict]]:
    """Attribue les équipes aux incidents par ordre de priorité, sans jamais proposer
    une même équipe à deux incidents.

    Renvoie une liste de (incident, résultat) dans l'ordre de priorité ; le résultat
    contient la clé 'rang' (1 = plus prioritaire).
    """
    ordonnes = sorted(incidents, key=cle_priorite)
    prises: set[int] = set()
    resultats = []
    total = len(ordonnes)

    for rang, inc in enumerate(ordonnes, start=1):
        libres = [e for e in equipes if int(e["id"]) not in prises]
        r = proposer(inc, libres, graphe, quartiers)

        if r["equipe"] is not None:
            prises.add(int(r["equipe"]["id"]))
        else:
            # Si des équipes compatibles étaient disponibles ET pouvaient atteindre le quartier,
            # mais ont toutes été prises par des incidents plus prioritaires, on le dit explicitement.
            compatibles = CORRESPONDANCE.get(inc.get("type"), [])
            atteignables = itineraire.temps_depuis(graphe, inc["quartier_id"])
            existe_libre_au_depart = any(
                e["type"] in compatibles
                and e["statut"] == "disponible"
                and int(e["quartier_id"]) in atteignables
                for e in equipes
            )
            if existe_libre_au_depart:
                r["explication"] = "Aucune équipe disponible (déjà proposées aux incidents plus graves)."

        # Types dont les équipes disponibles sont toutes déjà proposées à un incident plus prioritaire :
        # le libellé doit dire « déjà proposées », et non « aucune disponible ».
        for type_eq in CORRESPONDANCE.get(inc.get("type"), []):
            tous_dispo = any(e["type"] == type_eq and e["statut"] == "disponible" for e in equipes)
            encore_libre = any(e["type"] == type_eq for e in libres if e["statut"] == "disponible")
            if tous_dispo and not encore_libre:
                r["explication"] = r["explication"].replace(
                    f"aucune équipe « {type_eq} » disponible",
                    f"les équipes « {type_eq} » disponibles sont déjà proposées",
                )

        r["explication"] = f"Priorité n°{rang}/{total} : " + r["explication"]
        r["rang"] = rang
        resultats.append((inc, r))

    return resultats
