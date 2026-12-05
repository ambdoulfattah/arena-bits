"""Calcul d'itinéraires sur le graphe des routes (networkx).

- Graphe non orienté : chaque route est utilisable dans les deux sens.
- Poids d'une route : temps_minutes, multiplié par 2 si l'état est 'ralentie'.
- Routes 'bloquee' : exclues du graphe (impraticables).
"""
import networkx as nx

FACTEUR_RALENTIE = 2


def poids_route(route: dict) -> float:
    temps = float(route["temps_minutes"])
    if route.get("etat") == "ralentie":
        return temps * FACTEUR_RALENTIE
    return temps


def construire_graphe(routes: list[dict]) -> nx.Graph:
    graphe = nx.Graph()
    for route in routes:
        if route.get("etat") == "bloquee":
            continue
        graphe.add_edge(
            int(route["quartier_a_id"]),
            int(route["quartier_b_id"]),
            weight=poids_route(route),
        )
    return graphe


def plus_court_chemin(
    graphe: nx.Graph, quartiers: dict[int, str], source_id: int, cible_id: int
) -> dict | None:
    """Renvoie {'chemin': [noms des quartiers], 'minutes': total} ou None si aucun chemin."""
    source_id, cible_id = int(source_id), int(cible_id)
    if source_id == cible_id:
        return {"chemin": [quartiers.get(source_id, str(source_id))], "minutes": 0.0}
    try:
        chemin_ids = nx.dijkstra_path(graphe, source_id, cible_id, weight="weight")
        minutes = nx.dijkstra_path_length(graphe, source_id, cible_id, weight="weight")
    except (nx.NetworkXNoPath, nx.NodeNotFound):
        return None
    return {
        "chemin": [quartiers.get(n, str(n)) for n in chemin_ids],
        "minutes": float(minutes),
    }


def temps_depuis(graphe: nx.Graph, source_id: int) -> dict[int, float]:
    """Temps de trajet minimal depuis source_id vers chaque quartier atteignable."""
    source_id = int(source_id)
    if source_id not in graphe:
        return {source_id: 0.0}
    return dict(nx.single_source_dijkstra_path_length(graphe, source_id, weight="weight"))
