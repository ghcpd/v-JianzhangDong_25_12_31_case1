def calculate_average(items: list[dict], field: str) -> float:
    values = [item[field] for item in items if field in item]
    if not values:
        return 0.0
    return sum(values) / len(values)
