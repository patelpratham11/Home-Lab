
def format_news(headlines: list[dict]) -> str:
    """Format headlines returned by the Home Lab API."""

    if not headlines:
        return (
            "I couldn't retrieve news headlines right now. "
            "Please try again later."
        )

    lines = ["📰 LATEST NEWS"]
    current_category = None

    for story in headlines:
        if story["category"] != current_category:
            current_category = story["category"]
            lines.append(f"\n{current_category.upper()}")

        lines.append(
            f"• {story['title']}\n"
            f"  {story['source']}\n"
        )

    return "\n".join(lines)
