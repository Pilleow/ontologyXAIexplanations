"""Generuje wyjaśnienia SHAP na poziomie cech dla bazowego modelu cukrzycy,
a następnie agreguje je do wyjaśnień wysokopoziomowych opartych na ontologii,
używając mapowania zmienna -> grupa ontologiczna z ontology_mapping.py.

Poziom abstrakcji jest na razie ustalany ręcznie, jednym progiem wspólnym dla
wszystkich cech (parametr `--target-specificity`, skala specificity_score z
term_specificity.py: 1.0 = liść/bez grupowania, 0.0 = korzeń): każda
zmapowana cecha jest podciągana po swojej ścieżce do korzenia, aż jej
specificity_score spadnie do/poniżej tego progu, a jej wkład SHAP jest
sumowany w tak wybranej grupie. Adaptacyjny, zróżnicowany próg per cecha --
np. gdy specificity_score zostanie wzbogacony o dodatkowe sygnały
rozpoznawalności, nie tylko CHV i głębokość -- i pomiar wynikającej z tego
utraty wierności/informacji to wciąż otwarty problem metodologiczny, który
projekt musi rozwiązać.
"""

import joblib
import pandas as pd
import shap

from colors import BOLD, CYAN, GRAY, color, shap_color
from config.explain_defaults import DEFAULT_N_EXAMPLES, DEFAULT_TARGET_SPECIFICITY
from config.paths import PROCESSED_DIR
from features import FEATURE_TABLES, FEATURE_VARS
from ontology_mapping import build_feature_groups


def grouped_shap(shap_row: pd.Series, groups: dict[str, str]) -> pd.Series:
    labelled = shap_row.rename(index=lambda v: groups.get(v, v))
    return labelled.groupby(level=0).sum().sort_values(key=abs, ascending=False)


def print_group_table(groups: dict[str, str]) -> None:
    """Odwrócona tabela: grupa ontologiczna -> cechy, które się w niej
    łączą -- żeby było widać agregację (wiele cech -> jedna etykieta), nie
    tylko płaskie zmienna -> grupa. Grupy z >1 cechą (realna agregacja)
    pierwsze, potem pojedyncze (bez agregacji na tym poziomie)."""
    by_group: dict[str, list[str]] = {}
    for var, group in groups.items():
        by_group.setdefault(group, []).append(var)

    merged = sorted((g, vs) for g, vs in by_group.items() if len(vs) > 1)
    singles = sorted((g, vs) for g, vs in by_group.items() if len(vs) == 1)
    merged.sort(key=lambda item: -len(item[1]))

    print(color(f"Grupy ontologiczne łączące cechy ({len(merged)} grup, {len(singles)} bez agregacji):", BOLD))
    for group, vars_ in merged:
        group_str = color(f"{group} ({len(vars_)} cech)", CYAN)
        print(f"  {group_str}: {', '.join(vars_)}")


def print_explanation(
    seqn, note: str, X_test: pd.DataFrame, proba, shap_df: pd.DataFrame, groups: dict[str, str]
) -> None:
    p = proba[X_test.index.get_loc(seqn)]
    print(color(f"\n=== Respondent SEQN={seqn}  P(diabetes)={p:.2f}{note} ===", BOLD + CYAN))

    print(color("-- Feature-level SHAP (top 6) --", GRAY))
    feat_shap = shap_df.loc[seqn].sort_values(key=abs, ascending=False)
    for var, val in feat_shap.head(6).items():
        val_str = color(f"{val:+.3f}", shap_color(val))
        print(f"  {var:10s} {val_str}  (value={X_test.loc[seqn, var]})")

    print(color("-- Ontology-grouped SHAP (top 6) --", GRAY))
    group_shap = grouped_shap(shap_df.loc[seqn], groups)
    for group, val in group_shap.head(6).items():
        val_str = color(f"{val:+.3f}", shap_color(val))
        print(f"  {group:35s} {val_str}")


def main(
    n_examples: int = DEFAULT_N_EXAMPLES, target_specificity: float = DEFAULT_TARGET_SPECIFICITY
) -> None:
    model = joblib.load(PROCESSED_DIR / "diabetes_model.joblib")
    X_test = pd.read_parquet(PROCESSED_DIR / "X_test.parquet")
    y_test = pd.read_parquet(PROCESSED_DIR / "y_test.parquet")["label"]

    explainer = shap.TreeExplainer(model)
    shap_values = explainer(X_test)
    shap_df = pd.DataFrame(shap_values.values, columns=FEATURE_VARS, index=X_test.index)

    groups = build_feature_groups(
        FEATURE_VARS, FEATURE_TABLES, target_specificity=target_specificity
    )
    print_group_table(groups)

    proba = model.predict_proba(X_test)[:, 1]
    # wybierz kilku pacjentów wysokiego ryzyka (prawdziwie pozytywnych) jako przykłady ilustracyjne
    candidates = X_test.index[(y_test == 1) & (proba >= 0.5)]
    examples = list(candidates[:n_examples]) or list(X_test.index[:n_examples])

    for seqn in examples:
        print_explanation(seqn, "", X_test, proba, shap_df, groups)

    # dodatkowo: skrajne przypadki w całym zbiorze testowym, dla kontrastu
    # z powyższymi przykładami wysokiego ryzyka
    highest_seqn = X_test.index[proba.argmax()]
    lowest_seqn = X_test.index[proba.argmin()]
    print_explanation(
        highest_seqn, "  (najwyższe w całym zbiorze testowym)", X_test, proba, shap_df, groups
    )
    print_explanation(
        lowest_seqn, "  (najniższe w całym zbiorze testowym)", X_test, proba, shap_df, groups
    )


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(
        description="Wyjaśnienia SHAP na poziomie cech i pogrupowane ontologicznie."
    )
    parser.add_argument(
        "--target-specificity",
        type=float,
        default=DEFAULT_TARGET_SPECIFICITY,
        help=(
            "Próg na skali specificity_score (1.0 = liść/bez grupowania "
            "[domyślnie], 0.0 = korzeń), do którego wspinamy się po ontologii "
            "przed zsumowaniem SHAP."
        ),
    )
    parser.add_argument(
        "--n-examples",
        type=int,
        default=DEFAULT_N_EXAMPLES,
        help="Liczba przykładowych respondentów.",
    )
    args = parser.parse_args()
    main(n_examples=args.n_examples, target_specificity=args.target_specificity)
