def get_nested_value(doc, path):
    """
    Fetch nested value from dict using dot-notation.
    Supports array expansion with [].
    Example:
      get_nested_value(doc, "name.first")
      get_nested_value(doc, "curr_yr[].rvnu")
    """
    keys = path.split(".")
    current = [doc]  # always work on a list of candidates

    for k in keys:
        next_level = []
        is_array = k.endswith("[]")
        k_clean = k.replace("[]", "")

        for c in current:
            if isinstance(c, dict) and k_clean in c:
                val = c[k_clean]
                if is_array and isinstance(val, list):
                    next_level.extend(val)
                else:
                    next_level.append(val)
        current = next_level

    return current  # may return multiple values if [] used
