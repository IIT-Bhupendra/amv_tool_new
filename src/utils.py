from typing import Any, Dict, List, Union


def get_nested_value(doc: Dict, field_path: str) -> Union[List[Any], Any, None]:
    """
    Extract values from a document using dot (.) and [] notations.

    Rules:
      - '.'  -> normal descent, container (list/dict) is returned as-is
      - '[]' -> expand/flatten arrays at that position

    Examples:
        doc = {
            "groups": {
                "list1": ["prod1", "prod2"],
                "list2": ["prod11", "prod21"]
            },
            "curr_yr": [
                {"yr": 2025, "mnth": "jan"},
                {"yr": 2026, "mnth": "feb"}
            ]
        }

        get_nested_value(doc, "groups.list1")
        -> ["prod1", "prod2"]   (list container returned as-is)

        get_nested_value(doc, "curr_yr[].yr")
        -> [2025, 2026]         (values flattened from list elements)
    """
    parts = field_path.split(".")
    return _traverse(doc, parts)


def _traverse(current: Any, parts: List[str]) -> Union[List[Any], Any, None]:
    if not parts:
        return current

    part = parts[0]
    rest = parts[1:]

    # detect array expansion
    is_array = part.endswith("[]")
    key = part[:-2] if is_array else part

    if isinstance(current, dict):
        if key not in current:
            return None
        value = current[key]

        if not rest:
            return _expand(value) if is_array else value

        if is_array:
            if not isinstance(value, list):
                return None
            results = []
            for item in value:
                res = _traverse(item, rest)
                if isinstance(res, list):
                    results.extend(res)
                elif res is not None:
                    results.append(res)
            return results if results else None
        else:
            return _traverse(value, rest)

    elif isinstance(current, list):
        results = []
        for item in current:
            res = _traverse(item, parts)
            if isinstance(res, list):
                results.extend(res)
            elif res is not None:
                results.append(res)
        return results if results else None

    return None


def _expand(value: Any) -> List[Any]:
    """Force expand a value if it's a list, else wrap in list."""
    if isinstance(value, list):
        return value
    return [value]
