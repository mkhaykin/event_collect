# TODO избавиться от PLR2004
import json


def format_bytes(size: int) -> str:
    if size < 0:
        return "—"
    if size < 1024:  # noqa: PLR2004
        return f"{size} Б"
    if size < 1024 * 1024:  # noqa: PLR2004
        return f"{size / 1024:.1f} КБ"  # noqa: PLR2004
    if size < 1024 * 1024 * 1024:  # noqa: PLR2004
        return f"{size / (1024 * 1024):.1f} МБ"  # noqa: PLR2004
    return f"{size / (1024 * 1024 * 1024):.2f} ГБ"  # noqa: PLR2004


def format_payload_json(raw: str) -> str:
    stripped = raw.strip()
    if not stripped:
        return "{}"
    try:
        parsed = json.loads(stripped)
    except ValueError:
        return raw
    return json.dumps(parsed, ensure_ascii=False, indent=2)
