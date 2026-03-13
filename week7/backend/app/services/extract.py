import re

# Common imperative verbs that signal an action item
ACTION_VERBS = (
    "update", "fix", "review", "add", "remove", "delete", "create",
    "refactor", "implement", "deploy", "test", "check", "ensure",
    "write", "send", "schedule", "assign", "merge", "close", "open",
    "investigate", "resolve", "configure", "migrate", "optimize",
    "document", "verify", "submit", "approve", "release", "move",
    "rename", "upgrade", "install", "setup", "set up", "clean",
)

# Minimum character length for a line to be considered meaningful
_MIN_LENGTH = 5

# Pattern that strips leading bullet markers:  "- ", "* ", "1. ", "2) ", etc.
_BULLET_RE = re.compile(r"^(?:[-*]|\d+[.)]) ")


def _normalize_whitespace(text: str) -> str:
    """Collapse all runs of whitespace into a single space and strip."""
    return re.sub(r"\s+", " ", text).strip()


def _strip_bullet(line: str) -> str:
    """Remove a leading bullet / list marker from *line*."""
    return _BULLET_RE.sub("", line)


def _is_action_item(line: str) -> bool:
    """Return True when *line* looks like an action item."""
    lower = line.lower()

    # Explicit prefixes: "TODO: …" / "ACTION: …"
    if lower.startswith("todo:") or lower.startswith("action:"):
        return True

    # Ends with "!" — imperative tone
    if line.endswith("!"):
        return True

    # Starts with a known action verb
    first_word = lower.split()[0] if lower.split() else ""
    if first_word in ACTION_VERBS:
        return True

    return False


def extract_action_items(text: str) -> list[str]:
    """Extract unique action items from *text*.

    Supports bullet lists (``-``, ``*``, numbered), explicit TODO/ACTION
    prefixes, imperative-verb sentences, and exclamatory lines.
    Duplicates and very short / empty lines are discarded.
    """
    seen: set[str] = set()
    results: list[str] = []

    for raw_line in text.splitlines():
        line = _normalize_whitespace(raw_line)
        line = _strip_bullet(line)

        # Skip empty / too-short lines
        if len(line) < _MIN_LENGTH:
            continue

        if _is_action_item(line) and line not in seen:
            seen.add(line)
            results.append(line)

    return results


