from utils import get_nested_value

# Map string -> Python types
TYPE_MAP = {
    "string": str,
    "int": int,
    "float": float,
    "bool": bool,
    "list": list,
    "dict": dict
}

def validate_doc(doc: dict, schema: dict, metrics: dict):
    """
    Validates a single MongoDB document against schema rules.
    Updates metrics in-place.
    """

    # ---------------- Required Fields ----------------
    for f in schema.get("required", []):
        metrics[f"required_{f}"]["total"] += 1
        values = get_nested_value(doc, f)
        if not values:  # field missing
            metrics[f"required_{f}"]["failed"] += 1

    # ---------------- Data Types ----------------
    for f, dtype in schema.get("datatypes", {}).items():
        metrics[f"datatype_{f}"]["total"] += 1
        values = get_nested_value(doc, f)

        if not values:  # missing field
            metrics[f"datatype_{f}"]["failed"] += 1
            continue

        pytype = TYPE_MAP.get(dtype.lower())
        if not pytype:
            raise ValueError(f"Unsupported datatype '{dtype}' in schema for field {f}")

        for v in values:
            if not isinstance(v, pytype):
                metrics[f"datatype_{f}"]["failed"] += 1

    # ---------------- Categorical Values ----------------
    for f, allowed_values in schema.get("categorical", {}).items():
        metrics[f"categorical_{f}"]["total"] += 1
        values = get_nested_value(doc, f)

        if not values:
            metrics[f"categorical_{f}"]["failed"] += 1
            continue

        for v in values:
            if v not in allowed_values:
                metrics[f"categorical_{f}"]["failed"] += 1

    # ---------------- Numeric Ranges ----------------
    for f, rng in schema.get("ranges", {}).items():
        metrics[f"range_{f}"]["total"] += 1
        values = get_nested_value(doc, f)

        if not values:
            metrics[f"range_{f}"]["failed"] += 1
            continue

        for v in values:
            try:
                if v < rng["min"] or v > rng["max"]:
                    metrics[f"range_{f}"]["failed"] += 1
            except Exception:
                metrics[f"range_{f}"]["failed"] += 1  # wrong type or comparison error

    # ---------------- Size Constraints ----------------
    for f, limits in schema.get("size", {}).items():
        metrics[f"size_{f}"]["total"] += 1
        values = get_nested_value(doc, f)

        if not values:
            metrics[f"size_{f}"]["failed"] += 1
            continue

        for v in values:
            length = len(str(v))
            if length < limits["min"] or length > limits["max"]:
                metrics[f"size_{f}"]["failed"] += 1
