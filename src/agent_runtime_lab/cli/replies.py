"""Small helpers for building customer-facing reply text."""


def render(template: str, /, **fields: str) -> str:
    """Fill ``{name}`` placeholders in ``template`` from keyword arguments."""
    return template.format(**fields)


def join_lines(*lines: str, sep: str = "\n") -> str:
    """Join any number of lines; the separator can only be given by keyword."""
    return sep.join(lines)


def add_note(note: str, notes: list[str] | None = None) -> list[str]:
    """Append ``note`` to ``notes``, or to a new list when none is given."""
    if notes is None:
        notes = []
    notes.append(note)
    return notes
