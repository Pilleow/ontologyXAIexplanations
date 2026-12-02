"""Proste kody ANSI do kolorowania wyjścia skryptów w terminalu -- bez
zewnętrznej zależności (działa w każdym terminalu obsługującym ANSI)."""

RESET = "\033[0m"
BOLD = "\033[1m"
RED = "\033[31m"
GREEN = "\033[32m"
YELLOW = "\033[33m"
CYAN = "\033[36m"
GRAY = "\033[90m"


def color(text: str, code: str) -> str:
    return f"{code}{text}{RESET}"


def shap_color(value: float) -> str:
    """Znak wkładu SHAP w kontekście ryzyka cukrzycy: dodatni (zwiększa
    ryzyko) na czerwono, ujemny (zmniejsza) na zielono."""
    return RED if value >= 0 else GREEN
