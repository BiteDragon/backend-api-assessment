import time
from elasticsearch import Elasticsearch
from api.config.settings import settings

es_client = None

def get_es_client():
    global es_client
    if es_client is None:
        es_client = Elasticsearch(
            settings.elasticsearch_url,  
            verify_certs=False,
            ssl_show_warn=False
        )
    return es_client

def init_elasticsearch():
    import time
    max_retries = 5 
    retry_delay = 10 #used for retrying connections
    
    for attempt in range(max_retries):
        try:
            client = get_es_client()
            
            # Using ping() for the initial connection check 
            if client.ping():
                print("Elasticsearch is connected and ready.")
                
                # Index creation logic
                if not client.indices.exists(index=settings.elasticsearch_index):
                    
                    client.indices.create(
                        index=settings.elasticsearch_index,
                        body={
                            "mappings": {
                                "properties": {
                                    "name": {"type": "text"},
                                    "email": {"type": "keyword"},
                                    "role": {"type": "keyword"}
                                }
                            }
                        }
                    )
                    print(f"Created Elasticsearch index: {settings.elasticsearch_index}")
                else:
                    print(f"Elasticsearch index already exists: {settings.elasticsearch_index}")
                return "Success"

        except Exception as e:
            # Catch all connection-related exceptions and retry
            print(f"Waiting for Elasticsearch... (attempt {attempt + 1}/{max_retries})")
            time.sleep(retry_delay)
    
    # If the loop completes without success
    raise Exception("Elasticsearch not reachable after retries!")





