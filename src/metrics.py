def init_metrics(schema: dict) -> dict:
    metrics = {}
    for f in schema.get("required", []):
        metrics[f"required_{f}"] = {"failed": 0, "total": 0}
    for f in schema.get("datatypes", {}).keys():
        metrics[f"datatype_{f}"] = {"failed": 0, "total": 0}
    for f in schema.get("categorical", {}).keys():
        metrics[f"categorical_{f}"] = {"failed": 0, "total": 0}
    for f in schema.get("ranges", {}).keys():
        metrics[f"range_{f}"] = {"failed": 0, "total": 0}
    for f in schema.get("size", {}).keys():
        metrics[f"size_{f}"] = {"failed": 0, "total": 0}
    return metrics
