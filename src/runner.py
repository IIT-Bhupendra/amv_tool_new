import yaml
import multiprocessing as mp
from functools import partial
from pymongo import MongoClient
from dotenv import load_dotenv
import os

from metrics import init_metrics
from validators import validate_doc

load_dotenv()

MONGO_URI = os.getenv("MONGO_URI")
DB_NAME = os.getenv("DB_NAME")

# Each process gets its own client (safer than sharing)
def _worker(collection_name, schema, skip, limit):
    client = MongoClient(MONGO_URI, maxPoolSize=5)  # per-process pool cap
    db = client[DB_NAME]

    metrics = init_metrics(schema)
    cursor = db[collection_name].find().skip(skip).limit(limit).batch_size(500)

    for doc in cursor:
        validate_doc(doc, schema, metrics)

    client.close()
    return metrics


def merge_metrics(m1, m2):
    for key in m1:
        m1[key]["failed"] += m2[key]["failed"]
        m1[key]["total"] += m2[key]["total"]
    return m1


def run_validation(processes=4, chunk_size=5000):
    with open("src/config/rules.yaml", "r") as f:
        rules = yaml.safe_load(f)

    client = MongoClient(MONGO_URI)
    db = client[DB_NAME]
    final_metrics = {}

    for collection_name, schema in rules.items():
        print(f"Validating collection: {collection_name}")

        total_docs = db[collection_name].count_documents({})
        tasks = []
        for skip in range(0, total_docs, chunk_size):
            tasks.append((collection_name, schema, skip, chunk_size))

        pool = mp.Pool(processes=processes)
        worker_func = partial(_worker)

        results = pool.starmap(_worker, tasks)
        pool.close()
        pool.join()

        # merge all partial metrics
        merged = init_metrics(schema)
        for r in results:
            merged = merge_metrics(merged, r)

        final_metrics[collection_name] = merged

    client.close()
    return final_metrics
