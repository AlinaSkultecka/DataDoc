def validate_search_query(query: str) -> str:
    """Validate basic scientific search query formatting."""

    query = query.strip()

    if not query:
        raise ValueError("Search query cannot be empty")

    if len(query) > 500:
        raise ValueError("Search query is too long")

    if "?" in query:
        raise ValueError(
            "Search query contains a question mark"
        )

    # Check that quotation marks are balanced.
    if query.count('"') % 2 != 0:
        raise ValueError(
            "Search query contains unbalanced quotes"
        )

    # Check that parentheses are balanced.
    depth = 0

    for character in query:

        if character == "(":
            depth += 1

        elif character == ")":
            depth -= 1

            if depth < 0:
                raise ValueError(
                    "Search query contains unbalanced parentheses"
                )

    if depth != 0:
        raise ValueError(
            "Search query contains unbalanced parentheses"
        )

    return query