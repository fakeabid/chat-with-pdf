import chromadb

# Create a local ChromaDB instance (stores data in memory for now)
client = chromadb.Client()

# A collection is like a table in a regular database
collection = client.create_collection("test")

# Add some sentences to the collection
collection.add(
    documents=[
        "The company cafeteria is open from 9am to 3pm.",
        "Employees must submit leave requests two weeks in advance.",
        "The IT helpdesk is located on the second floor.",
        "Annual performance reviews are conducted every December.",
        "The WiFi password for the office is updated every month."
    ],
    ids=["doc1", "doc2", "doc3", "doc4", "doc5"]
)

# Now search by meaning — not by keyword
results = collection.query(
    query_texts=["how do I request time off?"],
    n_results=2
)

print(results["documents"])