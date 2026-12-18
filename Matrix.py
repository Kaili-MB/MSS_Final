import pandas as pd
import networkx as nx


#1. Loading datasets


movies = pd.read_csv("movies.csv")
ratings = pd.read_csv("ratings.csv")
users = pd.read_csv("users.csv")






#2. Cleaning the ratings dataset
#Average duplicate ratings by the same user for the same movie


ratings_clean = ratings.groupby(
   ["user_id", "movie_id"],
   as_index=False
)["rating"].mean()




#Creating the user-movie rating matrix


rating_matrix = ratings_clean.pivot(
   index="user_id",
   columns="movie_id",
   values="rating"
)


#Include all users and movies, even if they have no ratings
rating_matrix = rating_matrix.reindex(
   index=users["user_id"].sort_values(),
   columns=movies["movie_id"].sort_values()
)


print("User-Movie Ratings Matrix:")
print(rating_matrix)


print("\nMatrix Dimensions:")
print(rating_matrix.shape)


#Save the matrix
rating_matrix.to_csv("user_movie_matrix.csv")




#4. Creating the weighted bipartite graph


#Create an empty graph
graph = nx.Graph()


#Add user nodes (Set U)
for user_id in users["user_id"]:
   graph.add_node(
       f"user_{user_id}",
       bipartite="users"
   )


#Add movie nodes (Set V)
for movie_id in movies["movie_id"]:
   graph.add_node(
       f"movie_{movie_id}",
       bipartite="movies"
   )


#Add edges between users and movies
#The rating is used as the edge weight
for _, row in ratings_clean.iterrows():


   user_node = f"user_{int(row['user_id'])}"
   movie_node = f"movie_{int(row['movie_id'])}"


   rating = row["rating"]


   graph.add_edge(
       user_node,
       movie_node,
       weight=rating
   )




#5. Creating an adjacency list with edge weights
adjacency_list = {}


for node in graph.nodes():
   adjacency_list[node] = []


for u, v, data in graph.edges(data=True):


   weight = data["weight"]


   adjacency_list[u].append((v, weight))
   adjacency_list[v].append((u, weight))


#6. Displaying graph information
print("\nWeighted Bipartite Graph")


print("\nUser Nodes (Set U):")
print([node for node in graph.nodes()
      if graph.nodes[node]["bipartite"] == "users"])


print("\nMovie Nodes (Set V):")
print([node for node in graph.nodes()
      if graph.nodes[node]["bipartite"] == "movies"])


print("\nWeighted Adjacency List:")
for node, neighbors in adjacency_list.items():
   print(f"{node}: {neighbors}")




#7. Displaying graph statistics
print("\nGraph Statistics:")
print("Number of nodes:", graph.number_of_nodes())
print("Number of edges:", graph.number_of_edges())


print("Number of users:",
     len([n for n in graph.nodes()
          if graph.nodes[n]["bipartite"] == "users"]))


print("Number of movies:",
     len([n for n in graph.nodes()
          if graph.nodes[n]["bipartite"] == "movies"]))


#8. Saving the graph's edges and weights
edge_data = []


for u, v, data in graph.edges(data=True):


   # Make sure users are listed first and movies second
   if u.startswith("user_"):
       user_node = u
       movie_node = v
   else:
       user_node = v
       movie_node = u


   edge_data.append({
       "user_id": user_node.replace("user_", ""),
       "movie_id": movie_node.replace("movie_", ""),
       "weight": data["weight"]
   })


edge_df = pd.DataFrame(edge_data)


edge_df.to_csv("weighted_bipartite_edges.csv", index=False)


print("\nWeighted graph edges saved to weighted_bipartite_edges.csv")
