'''Write a Python function that takes a NetworkX graph as 
input and returns the number of nodes in the graph that 
have a degree greater than 5 '''
import networkx as nx
def count_high_degree_nodes(G):
    count = 0

    for node in G.nodes():
        if G.degree(node) > 5:
            count +=1

    return count

G = nx.star_graph(6)

print(count_high_degree_nodes(G))