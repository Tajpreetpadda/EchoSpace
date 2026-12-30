"""Session-only results. Audio bytes are never stored here."""


def save(state, analysis: dict) -> None:
    state.setdefault("results", {})[analysis["name"]] = analysis


def all_results(state) -> list:
    return list(state.get("results", {}).values())


def clear(state) -> None:
    state.pop("results", None)
