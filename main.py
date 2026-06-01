import os, random, warnings
import random
import networkx as nx
from pyvis.network import Network
from visuel import build_pyvis, main_menu
from comu import initialiser_communautes, move_node, louvain_simple, extraire_communautes 

# GENERATION DU GRAPHE ALEATOIRE
def creation_graph_aleatoire(n=200, p=0.8):
    G = nx.MultiGraph()
    G.add_nodes_from(range(n))
    for i in range(n):
        for j in range(i + 1, n):
            if not G.has_edge(i, j):
                if random.random() < p:
                    G.add_edge(i, j)
    return G

# VERIFICATION DE LA CONNEXITE
def est_connexe(G):
    depart = next(iter(G.nodes()))
    visites = set()
    pile = [depart]
    while pile:
        sommet = pile.pop()
        if sommet not in visites:
            visites.add(sommet)
            for voisin in G.neighbors(sommet):
                pile.append(voisin)
    return len(visites) == G.number_of_nodes()

# INJECTION DE CLIQUES FRAUDULEUSES
def injecter_cliques(G, taille=6, nb=3):
    noeuds = list(G.nodes())
    if len(noeuds) < taille:
        print(f"Pas assez de noeuds ({len(noeuds)}) pour injecter une clique de taille {taille}")
        return G
    for _ in range(nb):
        groupe = random.sample(noeuds, taille)
        for i in range(len(groupe)):
            for j in range(i+1, len(groupe)):
                if not G.has_edge(groupe[i], groupe[j]):
                    G.add_edge(groupe[i], groupe[j])
    return G

# ALGORITHME DE BRON-KERBOSCH AVEC PIVOT
def bron_kerbosch(R, P, X, G, cliques):
    if not P and not X:
        if len(R) >= 3:
            cliques.append(frozenset(R))
        return
    pivot = max(P | X, key=lambda u: len(set(G.neighbors(u)) & P))
    voisins_pivot = set(G.neighbors(pivot))

    for v in list(P - voisins_pivot):
        voisins_v = set(G.neighbors(v))

        bron_kerbosch(
            R | {v},
            P & voisins_v,   # nouveaux candidats : voisins communs
            X & voisins_v,   # déjà traités : voisins communs
            G,
            cliques
        )
        P.remove(v)
        X.add(v)

# NETTOYAGE DU GRAPHE
def supprimer_boucles(G):
    for u, v in list(G.edges()):
        if u == v:
            G.remove_edge(u, v)
    return G

def supprimer_multiaretes(G):
    for u, v in list(G.edges()):
        while G.number_of_edges(u, v) > 1:
            G.remove_edge(u, v)
    return G

def nettoyer_graphe(G):
    supprimer_boucles(G)
    supprimer_multiaretes(G)
    return G

# DETECTION DES TRIANGLES
def detecter_triangles(G):
    triangles = set()
    for u in G.nodes():
        voisins_u = set(G.neighbors(u))
        for v in voisins_u:
            if v <= u:
                continue
            voisins_v = set(G.neighbors(v))
            communs = voisins_u & voisins_v
            for w in communs:
                if w > v:
                    triangles.add(tuple(sorted([u, v, w])))
    return list(triangles)

# POINT D'ENTREE DE LA DETECTION DE CLIQUES
def trouver_cliques(G):
    G_simple = nx.Graph(G)
    cliques = []
    bron_kerbosch(set(),set(G_simple.nodes()), set(),G_simple,cliques )
    return cliques

# FONCTION PRINCIPALE
def main(n=50, p=0.08, noise_ratio=0.175):
    # Boucle jusqu'à obtenir un graphe connexe
    while True:
        G = creation_graph_aleatoire(n, p)
        G = nettoyer_graphe(G)
        G = injecter_cliques(G, taille=10, nb=2)
        if est_connexe(G):
            break

    max_cliques = trouver_cliques(G)
    print("Nombre de cliques trouvées :", len(max_cliques))
    print("Tailles :", sorted([len(c) for c in max_cliques], reverse=True)[:10])

    if max_cliques:
        plus_grande = max(max_cliques, key=len)
    else:
        plus_grande = []
    print("Plus grande clique :", list(plus_grande), "taille :", len(plus_grande))

    communities = louvain_simple(G)
    groups = extraire_communautes(communities)

    print("Nombre de communautés :", len(groups))
    for i, g in enumerate(groups):
        print(f"Communauté {i}: {len(g)} sommets")
    print("Exemple :", groups[0])

    print("\n=== MENU VISUALISATION ===")
    print("1 - Graphe simple")
    print("2 - Cliques (Bron-Kerbosch)")

    choice = input("Choix : ")

    if choice == "1":
        build_pyvis(G, mode=1, output="graph_simple.html")
    elif choice == "2":

        build_pyvis(G, clique=plus_grande, mode=2, output="graph_clique.html")
    else:
        print("Choix invalide")

if __name__ == "__main__":
    main()