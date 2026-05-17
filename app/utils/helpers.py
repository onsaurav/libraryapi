def paginate_params(skip: int = 0, limit: int = 100) -> tuple[int, int]:
    skip = max(0, skip)
    limit = min(max(1, limit), 100)
    return skip, limit
