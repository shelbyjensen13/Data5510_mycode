'''Write a Python function that takes a NetworkX graph as input 
and returns the number of nodes in the graph.'''

def count_nodes(graph):
    return graph.number_of_nodes()

import networkx as nx
G = nx.Graph()

G.add_edges_from([(1,2), (2,3), (3,4)])

print(count_nodes(G))