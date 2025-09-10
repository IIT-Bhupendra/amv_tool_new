def validate_doc(doc: dict, schema: dict, metrics: dict):
    # Required fields
    for f in schema.get("required", []):
        metrics[f"required_{f}"]["total"] += 1
        if f not in doc:
            metrics[f"required_{f}"]["failed"] += 1

    # Datatypes
    for f, dtype in schema.get("datatypes", {}).items():
        metrics[f"datatype_{f}"]["total"] += 1
        if f in doc and not isinstance(doc[f], eval(dtype)):
            metrics[f"datatype_{f}"]["failed"] += 1

    # Categorical values
    for f, values in schema.get("categorical", {}).items():
        metrics[f"categorical_{f}"]["total"] += 1
        if f in doc and doc[f] not in values:
            metrics[f"categorical_{f}"]["failed"] += 1

    # Ranges
    for f, rng in schema.get("ranges", {}).items():
        metrics[f"range_{f}"]["total"] += 1
        if f in doc and (doc[f] < rng["min"] or doc[f] > rng["max"]):
            metrics[f"range_{f}"]["failed"] += 1

    # Size
    for f, limits in schema.get("size", {}).items():
        metrics[f"size_{f}"]["total"] += 1
        if f in doc:
            length = len(str(doc[f]))
            if length < limits["min"] or length > limits["max"]:
                metrics[f"size_{f}"]["failed"] += 1
