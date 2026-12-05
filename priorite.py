"""Calcul explicable de la gravité d'un incident.

Score = poids du type d'incident
      + nombre de victimes
      + somme des poids des mots-clés trouvés dans la description

Si la base contient déjà une gravité (colonne non vide), elle est utilisée telle quelle.
"""

# ---- Poids par type d'incident -------------------------------------------
POIDS_TYPE = {
    "accident": 2,
    "incendie": 3,
    "malaise": 2,
    "catastrophe_naturelle": 4,
    "autre": 1,
}

# ---- Mots-clés (en minuscules, sans tenir compte des accents) ------------
MOTS_CLES = {
    "inconscient": 2,
    "coince": 2,
    "gaz": 2,
    "critique": 2,
    "fumee": 1,
    "blesse": 1,
    "renverse": 1,
    "chute": 1,
}

# ---- Seuils : score minimum pour chaque niveau ---------------------------
SEUILS = [
    (7, "critique"),
    (5, "elevee"),
    (3, "moyenne"),
    (0, "faible"),
]

# Ordre d'affichage : du plus grave au moins grave.
ORDRE_GRAVITE = {"critique": 0, "elevee": 1, "moyenne": 2, "faible": 3}


def _sans_accents(texte: str) -> str:
    table = str.maketrans("éèêëàâäîïôöùûüçÉÈÊÀ", "eeeeaaaiioouuucEEEA")
    return (texte or "").translate(table).lower()


def score(incident: dict) -> int:
    total = POIDS_TYPE.get(incident.get("type"), 1)
    total += int(incident.get("nb_victimes") or 0)
    description = _sans_accents(incident.get("description"))
    for mot, poids in MOTS_CLES.items():
        if mot in description:
            total += poids
    return total


def gravite(incident: dict) -> str:
    """Renvoie faible, moyenne, elevee ou critique."""
    existante = incident.get("gravite")
    if existante:
        return existante
    s = score(incident)
    for seuil, niveau in SEUILS:
        if s >= seuil:
            return niveau
    return "faible"


def explication(incident: dict) -> str:
    """Phrase courte expliquant le score calculé."""
    if incident.get("gravite"):
        return f"Gravité enregistrée en base : {incident['gravite']}."
    s = score(incident)
    description = _sans_accents(incident.get("description"))
    trouves = [f"{mot} (+{poids})" for mot, poids in MOTS_CLES.items() if mot in description]
    morceaux = [
        f"type {incident.get('type')} (+{POIDS_TYPE.get(incident.get('type'), 1)})",
        f"{incident.get('nb_victimes') or 0} victime(s)",
    ]
    if trouves:
        morceaux.append("mots-clés : " + ", ".join(trouves))
    return f"Score {s} : " + " ; ".join(morceaux) + "."
