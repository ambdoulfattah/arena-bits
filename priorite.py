"""Calcul explicable de la gravité d'un incident.

Score = poids du type d'incident
      + nombre de victimes
      + somme des poids des mots-clés trouvés dans la description

Si la base contient déjà une gravité (colonne non vide), elle est utilisée telle quelle.

Bonus IA (facultatif) : un modèle Ollama peut proposer une gravité. Elle n'est retenue que si
elle est exactement l'une des 4 valeurs ; sinon, timeout ou erreur, la règle ci-dessus s'applique.
"""
import requests

# ---- Réglages IA ----------------------------------------------------------
MODEL_IA = "gemma2:2b"
OLLAMA_URL = "http://localhost:11434"
TIMEOUT_IA = 4  # secondes
VALEURS_IA = ("faible", "moyenne", "elevee", "critique")

# Cache en mémoire : identifiant d'incident -> gravité IA (ou None si l'IA n'a pas répondu).
_CACHE_IA: dict[int, str | None] = {}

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
    if incident.get("_gravite_eff"):  # gravité retenue par evaluer() (base, IA ou règle)
        return incident["_gravite_eff"]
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
    if incident.get("_source") == "IA":
        return f"Gravité déduite par l'IA ({incident['_gravite_eff']}) ; score de la règle : {score(incident)}."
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


# ---- Bonus IA -------------------------------------------------------------

def _prompt_ia(incident: dict) -> str:
    return (
        "Tu aides un centre d'urgence à classer la gravité d'un incident. "
        "Réponds par UN SEUL mot en minuscules, sans mise en forme, parmi : faible, moyenne, elevee, critique.\n"
        f"Type : {incident.get('type')}\n"
        f"Nombre de victimes : {incident.get('nb_victimes') or 0}\n"
        f"Description : {incident.get('description') or '(aucune)'}\n"
        "Réponse :"
    )


def gravite_ia(incident: dict) -> str | None:
    """Demande une gravité à Ollama. Renvoie la valeur seulement si elle est exactement l'une
    des 4 valeurs autorisées, sinon None (timeout, erreur, réponse inattendue).
    Le résultat est mis en cache par identifiant d'incident (y compris l'échec, pour ne pas
    relancer le modèle à chaque rafraîchissement)."""
    cle = incident.get("id")
    if cle in _CACHE_IA:
        return _CACHE_IA[cle]

    resultat = None
    try:
        reponse = requests.post(
            f"{OLLAMA_URL}/api/generate",
            json={
                "model": MODEL_IA,
                "prompt": _prompt_ia(incident),
                "stream": False,
                "keep_alive": "10m",  # garde le modèle chargé entre deux appels
                "options": {"temperature": 0, "num_predict": 5},
            },
            timeout=TIMEOUT_IA,
        )
        reponse.raise_for_status()
        # Seule la mise en forme est retirée (espaces, **gras**, point final) ; la valeur doit
        # ensuite être exactement l'une des 4 valeurs autorisées.
        texte = str(reponse.json().get("response", "")).strip().strip("*.").strip().lower()
        if texte in VALEURS_IA:
            resultat = texte
    except Exception:
        resultat = None  # Ollama éteint, timeout, JSON inattendu : on retombe sur la règle

    _CACHE_IA[cle] = resultat
    return resultat


def evaluer(incident: dict, utiliser_ia: bool) -> dict:
    """Gravité finale et sa source : 'base' (déjà en base), 'IA' ou 'règle'."""
    if incident.get("gravite"):
        return {"gravite": incident["gravite"], "source": "base", "score": score(incident)}
    if utiliser_ia:
        ia = gravite_ia(incident)
        if ia:
            return {"gravite": ia, "source": "IA", "score": score(incident)}
    return {"gravite": gravite(incident), "source": "règle", "score": score(incident)}


def enrichir(incident: dict, utiliser_ia: bool) -> dict:
    """Copie de l'incident avec la gravité retenue et sa source (utilisée par l'affichage et l'affectation)."""
    e = evaluer(incident, utiliser_ia)
    return {**incident, "_gravite_eff": e["gravite"], "_source": e["source"], "_score": e["score"]}
