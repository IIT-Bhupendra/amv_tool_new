from typing import Any, Dict, List, Union

def get_nested_value(doc: Dict, field_path: str) -> Union[List[Any], Any, None]:
    """
    Recursively extract all values from a nested document/list using a dot path.

    Examples:
        doc = { "a": { "b": [ {"c": 1}, {"c": 2} ] } }
        field_path = "a.b.c"
        -> [1, 2]
    """
    parts = field_path.split(".")
    return _traverse(doc, parts)


def _traverse(current: Any, parts: List[str]) -> Union[List[Any], Any, None]:
    if not parts:
        return current

    part = parts[0]
    rest = parts[1:]

    if isinstance(current, dict):
        if part not in current:
            return None
        return _traverse(current[part], rest)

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
