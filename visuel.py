import networkx as nx
from pyvis.network import Network

# PALETTE DE COULEURS POUR LES COMMUNAUTES
COMMUNITY_COLORS = [
    "#e63946", "#f4a261", "#2a9d8f", "#457b9d",
    "#a8dadc", "#e9c46a", "#264653", "#f77f00",
    "#7b2d8b", "#52b788"
]

# CONSTRUCTION ET EXPORT DU GRAPHE PYVIS

def build_pyvis(G, communities=None, clique=None, mode=1, output="graph.html"):

    net = Network(height="100vh", width="100%", bgcolor="#060a10", directed=False)
    if communities:
        unique_com = list(set(communities.values()))
        comm_map = {c: i for i, c in enumerate(unique_com)}

    for node in G.nodes():
        role = G.nodes[node].get("role", "I")
        size = 5
        # --- Choix de la couleur selon le mode ---
        if mode == 2:
            clique_nodes = set(clique) if clique else set()
            if clique and node in clique_nodes:
                color = "#ff0000"  # suspect
            else:
                color = "#808080"  # gris = sommet normal

        elif mode == 3 and communities:
            com = communities.get(node, 0)
            color = COMMUNITY_COLORS[comm_map[com] % len(COMMUNITY_COLORS)]

        else:

            color = "#4cc9f0"
        net.add_node(node,label=str(node),size=size,color=color,title=f"Node {node} | Role {role}" )

    for u, v in G.edges():
        net.add_edge(u, v)

    # Options physiques : moteur de simulation des positions
    net.set_options("""
    {
        "physics": {
            "enabled": true,
            "maxVelocity": 20,
            "timestep": 0.5,
            "stabilization": { "iterations": 100 }
        }
    }
    """)

    # Export final en fichier HTML
    net.write_html(output)
    print(f"Graphe exporté : {output}")


# MENU VISUALISATION (utilitaire)
def main_menu(G, communities):
    print("\n=== MENU VISUALISATION ===")
    print("1 - Graphe simple")
    print("2 - Cliques (Bron-Kerbosch)")
    print("3 - Communautés (Louvain)")