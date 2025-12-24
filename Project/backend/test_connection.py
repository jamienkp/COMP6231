from neo4j import GraphDatabase

URI = "neo4j://4.tcp.ngrok.io:10395"
USER = "neo4j"
PASSWORD = "test1111"

driver = GraphDatabase.driver(URI, auth=(USER, PASSWORD))

try:
    with driver.session() as session:
        result = session.run("RETURN 1 AS test")
        print("Connection OK:", result.single())
except Exception as e:
    print("Connection FAILED:", e)
finally:
    driver.close()
