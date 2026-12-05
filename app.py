"""ResQFlow - tableau de bord de coordination des interventions (MVP).

Lecture seule : aucune donnée n'est écrite. Pas de cache : la base est relue
à chaque rafraîchissement (toutes les 5 secondes).
"""
import html
from datetime import datetime

import folium
import pandas as pd
import streamlit as st
from streamlit_folium import st_folium

import affectation
import db
import itineraire
import priorite

st.set_page_config(page_title="ResQFlow", layout="wide")

COULEURS_GRAVITE = {
    "critique": "#b00020",
    "elevee": "#e65100",
    "moyenne": "#f9a825",
    "faible": "#2e7d32",
}
COULEURS_ETAT_ROUTE = {"normale": "#9e9e9e", "ralentie": "#ff9800", "bloquee": "#d50000"}
COULEURS_STATUT_EQUIPE = {
    "disponible": "#c8e6c9",
    "en_route": "#fff9c4",
    "sur_place": "#bbdefb",
    "indisponible": "#ffcdd2",
}


def _style_gravite(valeur):
    couleur = COULEURS_GRAVITE.get(valeur)
    return f"background-color: {couleur}; color: white; font-weight: bold" if couleur else ""


def _style_statut(valeur):
    couleur = COULEURS_STATUT_EQUIPE.get(valeur)
    return f"background-color: {couleur}" if couleur else ""


def _charger():
    """Relit la base (aucun cache)."""
    quartiers = db.get_quartiers()
    return {
        "quartiers": quartiers,
        "noms": {q["id"]: q["nom"] for q in quartiers},
        "coords": {q["id"]: (float(q["latitude"]), float(q["longitude"])) for q in quartiers},
        "routes": db.get_routes(),
        "equipes": db.get_equipes(),
        "incidents_a_traiter": db.get_incidents_a_traiter(),
    }


def _popup(titre, lignes):
    """Popup cliquable : titre (nom) + lignes « libellé : valeur » (type, gravité...)."""
    corps = "".join(f"<br><b>{html.escape(str(k))}</b> : {html.escape(str(v))}" for k, v in lignes)
    return folium.Popup(f"<b>{html.escape(str(titre))}</b>{corps}", max_width=280)


def _carte(donnees):
    coords = donnees["coords"]
    centre = (
        sum(lat for lat, _ in coords.values()) / len(coords),
        sum(lon for _, lon in coords.values()) / len(coords),
    )
    carte = folium.Map(location=centre, zoom_start=13, tiles="OpenStreetMap")

    for route in donnees["routes"]:
        a, b = int(route["quartier_a_id"]), int(route["quartier_b_id"])
        if a not in coords or b not in coords:
            continue
        etat = route["etat"]
        folium.PolyLine(
            [coords[a], coords[b]],
            color=COULEURS_ETAT_ROUTE.get(etat, "#9e9e9e"),
            weight=6 if etat == "bloquee" else 4,
            dash_array="6, 6" if etat == "bloquee" else None,
            tooltip=f"{donnees['noms'][a]} - {donnees['noms'][b]} : {etat} ({route['temps_minutes']} min)",
        ).add_to(carte)

    for q in donnees["quartiers"]:
        folium.CircleMarker(
            coords[q["id"]],
            radius=6,
            color="#37474f",
            fill=True,
            fill_color="#37474f",
            tooltip=q["nom"],
            popup=_popup(
                q["nom"],
                [("Type", "Quartier")],
            ),
        ).add_to(carte)

    for inc in donnees["incidents_a_traiter"]:
        niveau = priorite.gravite(inc)
        nom_quartier = donnees["noms"].get(int(inc["quartier_id"]), "?")
        folium.CircleMarker(
            coords[int(inc["quartier_id"])],
            radius=11,
            color=COULEURS_GRAVITE[niveau],
            fill=True,
            fill_color=COULEURS_GRAVITE[niveau],
            fill_opacity=0.8,
            tooltip=f"Incident #{inc['id']} ({niveau})",
            popup=_popup(
                f"Incident #{inc['id']} – {nom_quartier}",
                [
                    ("Type", inc["type"]),
                    ("Gravité", niveau),
                    ("Victimes", inc["nb_victimes"]),
                    ("Statut", inc["statut"]),
                ],
            ),
        ).add_to(carte)

    for e in donnees["equipes"]:
        lat, lon = coords[int(e["quartier_id"])]
        folium.Marker(
            (lat + 0.0008, lon + 0.0008),
            icon=folium.Icon(color="blue", icon="info-sign"),
            tooltip=e["nom"],
            popup=_popup(
                e["nom"],
                [
                    ("Type", e["type"]),
                    ("Statut", e["statut"]),
                    ("Quartier", donnees["noms"].get(int(e["quartier_id"]), "?")),
                ],
            ),
        ).add_to(carte)

    return carte


@st.fragment(run_every=5)
def tableau_de_bord():
    try:
        donnees = _charger()
    except Exception as err:  # base injoignable : on l'affiche sans planter l'app
        st.error(f"Connexion à la base impossible : {err}")
        st.caption(f"Tentative à {datetime.now():%H:%M:%S}")
        return

    graphe = itineraire.construire_graphe(donnees["routes"])
    noms = donnees["noms"]

    # Gravité retenue par incident : base, IA (si l'interrupteur est actif) ou règle.
    utiliser_ia = bool(st.session_state.get("use_ia", False))
    donnees["incidents_a_traiter"] = [
        priorite.enrichir(i, utiliser_ia) for i in donnees["incidents_a_traiter"]
    ]

    # (a) incidents à traiter, triés par gravité (du plus grave au moins grave)
    lignes = []
    for inc in donnees["incidents_a_traiter"]:
        niveau = priorite.gravite(inc)
        lignes.append({
            "id": inc["id"],
            "type": inc["type"],
            "gravité": niveau,
            "source": inc["_source"],
            "score règle": priorite.score(inc),
            "victimes": inc["nb_victimes"],
            "quartier": noms.get(int(inc["quartier_id"]), "?"),
            "statut": inc["statut"],
            "_ordre": priorite.ORDRE_GRAVITE[niveau],
            "_inc": inc,
        })
    # Même ordre de priorité que l'attribution : gravité, victimes, date de signalement
    lignes.sort(key=lambda l: affectation.cle_priorite(l["_inc"]))

    st.subheader("Incidents à traiter")
    if lignes:
        df_inc = pd.DataFrame(
            [{k: v for k, v in l.items() if not k.startswith("_")} for l in lignes]
        )
        st.dataframe(df_inc.style.map(_style_gravite, subset=["gravité"]), hide_index=True)
    else:
        st.info("Aucun incident à traiter.")

    # (b) état des équipes
    st.subheader("Équipes")
    df_eq = pd.DataFrame([
        {
            "id": e["id"],
            "nom": e["nom"],
            "type": e["type"],
            "quartier": noms.get(int(e["quartier_id"]), "?"),
            "statut": e["statut"],
        }
        for e in donnees["equipes"]
    ])
    st.dataframe(df_eq.style.map(_style_statut, subset=["statut"]), hide_index=True)

    # (c) proposition par incident : équipe, itinéraire, temps
    st.subheader("Propositions d'affectation (non enregistrées)")
    propositions = affectation.proposer_toutes(
        donnees["incidents_a_traiter"], donnees["equipes"], graphe, noms
    )
    for inc, r in propositions:
        # Nom du quartier lu directement depuis quartier_id de l'incident
        nom_quartier = noms.get(int(inc["quartier_id"]), "?")
        niveau = priorite.gravite(inc)
        with st.container(border=True):
            st.markdown(
                f"**Incident #{inc['id']} – {inc['type']}** à {nom_quartier} · gravité : **{niveau}** "
                f"(source : {inc['_source']}, score règle : {priorite.score(inc)})"
            )
            if inc.get("description"):
                st.caption(inc["description"])
            st.write(f"Calcul de gravité : {priorite.explication(inc)}")
            if r["equipe"] is None:
                st.warning(r["explication"])
            else:
                st.success(r["explication"])
                if r["itineraire"]:
                    st.write(
                        f"Itinéraire : {' → '.join(r['itineraire']['chemin'])} "
                        f"({r['itineraire']['minutes']:.0f} min)"
                    )

    # (d) carte
    st.subheader("Carte")
    # Clé fixe + returned_objects vide : la carte n'est pas remontée à chaque rafraîchissement
    # (tant que les données ne changent pas) et un clic ne relance pas l'application.
    st_folium(_carte(donnees), key="carte_resqflow", height=520, returned_objects=[])
    st.caption("Routes rouges en pointillés : bloquées. Oranges : ralentissement (temps x2).")

    # (e) dernière actualisation
    st.caption(f"Dernière actualisation : {datetime.now():%d/%m/%Y %H:%M:%S}")


def formulaire_signalement():
    """Formulaire opérateur : insère UN incident (statut nouveau, gravité NULL)."""
    with st.sidebar:
        st.header("Signaler un incident")
        try:
            types = db.get_enum_values("incidents", "type")
            quartiers = db.get_quartiers()
        except Exception as err:
            st.error(f"Base indisponible : {err}")
            return

        noms_q = {q["id"]: q["nom"] for q in quartiers}
        with st.form("signalement"):
            type_inc = st.selectbox(
                "Type *",
                options=[""] + types,
                format_func=lambda v: "— choisir —" if v == "" else v,
            )
            quartier_id = st.selectbox(
                "Quartier *",
                options=[None] + [q["id"] for q in quartiers],
                format_func=lambda i: "— choisir —" if i is None else noms_q[i],
            )
            victimes = st.number_input("Nombre de victimes", min_value=0, value=0, step=1)
            description = st.text_area("Description (facultative)")
            envoyer = st.form_submit_button("Enregistrer")

        if envoyer:
            if not type_inc:
                st.error("Le type est obligatoire.")
            elif quartier_id is None:
                st.error("Le quartier est obligatoire.")
            elif victimes < 0:
                st.error("Le nombre de victimes doit être positif ou nul.")
            else:
                try:
                    nouvel_id = db.insert_incident(type_inc, quartier_id, int(victimes), description.strip())
                    st.success(
                        f"Incident enregistré (n°{nouvel_id}). "
                        "Le tableau de bord le prendra en compte au prochain rafraîchissement."
                    )
                except Exception as err:
                    st.error(f"Enregistrement impossible : {err}")


with st.sidebar:
    st.toggle(
        "Utiliser l'IA",
        value=False,
        key="use_ia",
        help="Demande une gravité à Ollama (gemma2:2b). Si Ollama ne répond pas, la règle s'applique.",
    )

formulaire_signalement()
st.title("ResQFlow – Tableau de bord")
tableau_de_bord()
