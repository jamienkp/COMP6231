from neo4j import GraphDatabase
import os

# NEO4J_URI = "neo4j://localhost:7687"
NEO4J_URI = "neo4j://20.3.235.187:7687"
NEO4J_USER = "neo4j"
NEO4J_PASSWORD = "Neo4jPass123"

driver = GraphDatabase.driver(NEO4J_URI, auth=(NEO4J_USER, NEO4J_PASSWORD))

def run_query(query: str, params: dict = None):
    with driver.session() as session:
        result = session.run(query, params or {})
        return result.data()
