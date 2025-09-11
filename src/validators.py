from typing import Dict, Any, List
from bson.decimal128 import Decimal128
from datetime import datetime, date
from core.utils import get_nested_value


# Mapping schema datatypes to multiple valid Python/Mongo types
TYPE_MAP = {
    "string": (str,),
    "int": (int,),
    "float": (float, Decimal128, int),
    "decimal": (Decimal128, float, int),
    "number": (int, float, Decimal128),
    "bool": (bool,),
    "list": (list,),
    "dict": (dict,),
    "date": (date, datetime)
}


def validate_doc(doc: dict, schema: dict, metrics: dict):
    """
    Validate a MongoDB document against schema rules.
    Updates metrics in-place.
    Respects dot vs [] notation for nested values.
    """

    # ---------------- Required Fields ----------------
    for f in schema.get("required", []):
        values = get_nested_value(doc, f)

        if values is None:
            metrics[f"required_{f}"]["total"] += 1
            metrics[f"required_{f}"]["failed"] += 1
            continue

        if not isinstance(values, list):
            values = [values]

        for v in values:
            metrics[f"required_{f}"]["total"] += 1
            if v is None or v == "":
                metrics[f"required_{f}"]["failed"] += 1

    # ---------------- Data Types ----------------
    for f, dtype in schema.get("datatypes", {}).items():
        values = get_nested_value(doc, f)
        pytypes = TYPE_MAP.get(dtype.lower())

        if pytypes is None:
            raise ValueError(f"Unsupported datatype '{dtype}' in schema for field {f}")

        if values is None:
            metrics[f"datatype_{f}"]["total"] += 1
            metrics[f"datatype_{f}"]["failed"] += 1
            continue

        # values may be a list if [] was in path, or container otherwise
        if not isinstance(values, list) or f.endswith("[]"):
            values = [values]

        for v in values:
            metrics[f"datatype_{f}"]["total"] += 1
            if not isinstance(v, pytypes):
                metrics[f"datatype_{f}"]["failed"] += 1

    # ---------------- Categorical Values ----------------
    for f, allowed_values in schema.get("categorical", {}).items():
        values = get_nested_value(doc, f)

        if values is None:
            metrics[f"categorical_{f}"]["total"] += 1
            metrics[f"categorical_{f}"]["failed"] += 1
            continue

        if not isinstance(values, list):
            values = [values]

        for v in values:
            metrics[f"categorical_{f}"]["total"] += 1
            if v not in allowed_values:
                metrics[f"categorical_{f}"]["failed"] += 1

    # ---------------- Numeric Ranges ----------------
    for f, rng in schema.get("ranges", {}).items():
        values = get_nested_value(doc, f)

        if values is None:
            metrics[f"range_{f}"]["total"] += 1
            metrics[f"range_{f}"]["failed"] += 1
            continue

        if not isinstance(values, list):
            values = [values]

        for v in values:
            metrics[f"range_{f}"]["total"] += 1
            try:
                if not (rng["min"] <= float(v) <= rng["max"]):
                    metrics[f"range_{f}"]["failed"] += 1
            except Exception:
                metrics[f"range_{f}"]["failed"] += 1

    # ---------------- Size Constraints ----------------
    for f, limits in schema.get("size", {}).items():
        values = get_nested_value(doc, f)

        if values is None:
            metrics[f"size_{f}"]["total"] += 1
            metrics[f"size_{f}"]["failed"] += 1
            continue

        if not isinstance(values, list):
            values = [values]

        for v in values:
            metrics[f"size_{f}"]["total"] += 1
            try:
                length = len(str(v))
                if length < limits["min"] or length > limits["max"]:
                    metrics[f"size_{f}"]["failed"] += 1
            except Exception:
                metrics[f"size_{f}"]["failed"] += 1
