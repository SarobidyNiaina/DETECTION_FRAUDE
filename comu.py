import os, random, warnings
import random
import numpy as np
import pandas as pd
import networkx as nx
from pyvis.network import Network


def initialiser_communautes(G):
    return {node: node for node in G.nodes()}

# COMPTAGE DES COMMUNAUTES VOISINES
def voisins_communautes(G, node, communities):
    counts = {}
    for voisin in G.neighbors(node):
       
        com = communities[voisin]
        # Incrémente le compteur pour cette communauté
        counts[com] = counts.get(com, 0) + 1
    return counts

# DEPLACEMENT D'UN SOMMET VERS LA MEILLEURE COMMUNAUTE
def move_node(G, node, communities):
    counts = voisins_communautes(G, node, communities)
    if not counts:
        return communities
    best_com = max(counts, key=counts.get)
    communities[node] = best_com
    return communities

# ALGORITHME DE LOUVAIN SIMPLIFIE
def louvain_simple(G, max_iter=10):
    # Initialisation : chaque sommet est sa propre communauté
    communities = initialiser_communautes(G)
    for _ in range(max_iter):
        changed = False
        for node in G.nodes():
            old = communities[node]
            communities = move_node(G, node, communities)
            
            if communities[node] != old:
                changed = True
     
        if not changed:
            break
    return communities

# EXTRACTION DES COMMUNAUTES
def extraire_communautes(communities):
    groups = {}
    for node, com in communities.items():
        if com not in groups:
            groups[com] = []
        
        groups[com].append(node)
    
    return list(groups.values())