# importing libraries 
# Directed graph will help with the forward and backward movement of the exchanges lines.

import networkx as nx
import requests
import json
from itertools import combinations

# match id's with ticker symbols
coin_symbols = {
    'ethereum': 'eth',
    'bitcoin': 'btc',
    'litecoin': 'ltc',
    'ripple': 'xrp',
    'cardano': 'ada',
    'bitcoin-cash': 'bch',
    'eos': 'eos'
}

# list of exchange currencies supported in our request
quote_symbols = ['eth', 'btc', 'ltc', 'xrp', 'bch', 'eos']

# API pull
url = "https://api.coingecko.com/api/v3/simple/price"

# API parameters
parameters = {
    'ids': ','.join(coin_symbols.keys()),
    'vs_currencies': 'usd,eth,btc,ltc,xrp,bch,eos',
    'incude_last_updated_at': 'true'
}

# crypto prices
response = requests.get(url, params=parameters, timeout=20)

# API error check
response.raise_for_status()

# convert to json data
crypto_data = response.json()
print("Cryptocurrency prices successfully retrieved.")

'''Graph creation'''

# create a graph
g = nx.DiGraph()

# add all 7 nodes
currency_symbols = list(coin_symbols.values())
g.add_nodes_from(currency_symbols)

# list to store weighted edges
edges = []

# loop through cryptocurrencies with direct exchange rates
for coin_id, from_currency in coin_symbols.items():

    # skip ada bc it's missing
    if from_currency != 'ada':

        # loop through available exchange currencies
        for to_currency in quote_symbols:

            #skip exchanging a currency for itself
            if from_currency != to_currency:

                # exchange rate
                exchange_rate = crypto_data[coin_id][to_currency]

                # add weighted edge
                edges.append(
                    (from_currency, to_currency, exchange_rate)
                )

'''adding ada back in with exchange rates'''

# get usd prices for all seven cryptos
usd_prices = {}

for con_id, ticker in coin_symbols.items():
    usd_prices[ticker] = crypto_data[coin_id]['usd']

# calculate exchange rates involving Cardano
for currency in currency_symbols:

    # skip ada exchange for ada
    if currency != 'ada':

        # calculate ada to the other cryptos
        ada_to_currency = (
            usd_prices['ada']/usd_prices[currency]
        )

        # calculate ada to other cryptos
        currency_to_ada = (
            usd_prices[currency]/usd_prices['ada']
        )

        # both directed edges
        edges.append(('ada', currency, ada_to_currency))
        edges.append((currency, 'ada', currency_to_ada))

# add all weighted edges to da graph
g.add_weighted_edges_from(edges)

'''Graph info'''

print("\nGraph Nodes:")
print(list(g.nodes))
print("\nNumber of Nodes:", g.number_of_nodes())
print("Number of Edges:", g.number_of_edges())

'''Function for path weights'''

def calculate_path_weight(graph, path):

    # start path at 1
    path_weight = 1.0

    # multiply weights of every edge in path
    for index in range(len(path)-1):
        current_currency = path[index]
        next_currency = path[index + 1]
        path_weight *= graph[current_currency][next_currency]['weight']
    return path_weight

'''All paths and calculated weight factors'''

# initialize variables ot track the smallest and greatest factors
smallest_factor = float('inf')
greatest_factor = 0

# store paths
smallest_paths = None
greatest_paths = None

# loop through all unique pairs
for start_currency, end_currency in combinations(currency_symbols, 2):
    print("\n\nPaths from:", start_currency, "to", end_currency)
    print("-" * 60)

    # every possible simple path between two currencies
    all_paths = nx.all_simple_paths(
        g, source=start_currency, target=end_currency
    )

    # loop through each path
    for path in all_paths:

        # calculate the forward path weight
        forward_weight = calculate_path_weight(g, path)

        # reverse path to calculate return trip
        reverse_path = path[::-1]

        # calculate reverse path weight
        reverse_weight = calculate_path_weight(g, reverse_path)

        # multiple both path weights for weight factor
        weight_factor = forward_weight * reverse_weight

        # forward path and weight
        print(path, forward_weight)

        # reverse path and weight
        print(reverse_path, reverse_weight)

        # weight factor
        print("Weight Factor:", weight_factor)
        print()

        # check for smallest weight factor
        if weight_factor < smallest_factor:
            smallest_factor = weight_factor
            smallest_paths = (path, reverse_path)

        # check greatest weight factor 
        if weight_factor > greatest_factor:
            greatest_factor = weight_factor
            greatest_paths = (path, reverse_path)

'''final results'''

print("\n")
print("=" *60)
print("Final arbitrage results")
print("="*60)

print("n\Smallest paths weight factor:", smallest_factor)
print("Paths:", smallest_paths[0], smallest_paths[1])

print("n\Greatest paths weight factor:", greatest_factor)
print("Paths:", greatest_paths[0], greatest_paths[1])

print("n\Program completed successfully")




