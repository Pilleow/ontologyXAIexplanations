"""Wyszukuje mapowania ontologiczne (EFO / NCIT / FOODON) dla zmiennych NHANES
oraz przodków (is_a) każdego zmapowanego terminu, na podstawie tabel
ccb-hms/NHANES-metadata sklonowanych do external/NHANES-metadata.

Grupowanie "jeden poziom wyżej" jest sterowane progiem na skali
specificity_score (`target_specificity`, ta sama skala co w
term_specificity.py: 1.0 = liść, 0.0 = korzeń), nie ustaloną liczbą hopów.
specificity_score jest, gdzie to możliwe, oparty na dopasowaniu etykiety do
Consumer Health Vocabulary (chv_familiarity.py); dla węzłów bez trafienia w
CHV zostaje strukturalny fallback z głębokości (patrz
specificity_along_chain_with_chv).

WYBÓR GAŁĘZI w poli-hierarchii (ancestor_chains, gdy węzeł ma kilku
rodziców) to osobna decyzja i NIE używa CHV -- od 2026-12-02 decyduje
podobieństwo embeddingowe (term_embeddings.py), bo CHV jako słownik tylko
dla medycyny po angielsku źle się generalizował na tę rolę (promował
szerokie, popularne-słownie kategorie, nie trafne). CHV zostaje tylko przy
liczeniu samej WARTOŚCI specificity_score, gdzie dotychczas działało
dobrze -- te dwie role są rozdzielone, patrz docstring ancestor_chains i
specificity_along_chain_with_chv.
"""

from dataclasses import dataclass

import pandas as pd

from chv_familiarity import chv_familiarity, is_generic_node, load_chv_scores
from config.ontology_overrides import MANUAL_OVERRIDES
from config.paths import ONTOLOGY_LABELS, VARIABLE_MAPPINGS
from term_embeddings import embed_labels, label_similarity
from term_specificity import load_parent_map


@dataclass
class OntologyMapping:
    variable: str
    table: str
    source_term: str
    term_label: str
    term_curie: str
    ontology: str
    score: float


def load_variable_mappings(tables: list[str]) -> dict[str, OntologyMapping]:
    """Najlepsze (o najwyższym wyniku) mapowanie ontologiczne dla każdej
    zmiennej NHANES, ograniczone do podanych tabel i do wierszy, które
    faktycznie rozwiązały się do jakiegoś terminu ontologicznego, z
    naniesionymi MANUAL_OVERRIDES."""
    df = pd.read_csv(VARIABLE_MAPPINGS, sep="\t", dtype=str)
    df["MappingScore"] = pd.to_numeric(df["MappingScore"], errors="coerce")
    df = df[df.Table.isin(tables) & df.MappedTermCURIE.notna()]
    df = df.sort_values("MappingScore", ascending=False).drop_duplicates("Variable")

    mappings: dict[str, OntologyMapping] = {}
    for row in df.itertuples():
        mappings[row.Variable] = OntologyMapping(
            variable=row.Variable,
            table=row.Table,
            source_term=row.SourceTerm,
            term_label=row.MappedTermLabel,
            term_curie=row.MappedTermCURIE,
            ontology=row.Ontology,
            score=row.MappingScore,
        )

    for var, (curie, label) in MANUAL_OVERRIDES.items():
        existing = mappings.get(var)
        mappings[var] = OntologyMapping(
            variable=var,
            table=existing.table if existing else "",
            source_term=existing.source_term if existing else "",
            term_label=label,
            term_curie=curie,
            ontology=curie.split(":")[0],
            score=1.0,
        )
    return mappings


def load_labels(curies: set[str]) -> dict[str, str]:
    """Etykieta (label) dla podanego zbioru CURIE, z ontology_labels.tsv."""
    label_of: dict[str, str] = {}
    with open(ONTOLOGY_LABELS, encoding="utf-8") as fh:
        next(fh)  # nagłówek
        for line in fh:
            parts = line.rstrip("\n").split("\t")
            subject, label = parts[0], parts[1]
            if subject in curies:
                label_of[subject] = label
    return label_of


def ancestor_chains(leaf_curies: set[str]) -> dict[str, list[str]]:
    """Dla każdego liścia: zdeterminowany łańcuch od liścia (chain[0]) do
    korzenia (chain[-1], węzła bez dalszego rodzica). Gdy węzeł ma kilku
    rodziców (polihierarchia EFO/NCIT), wybór gałęzi NIE jest "pierwszy
    znaleziony w pliku". To miało znaczenie w praktyce: dla zawału serca
    (Myocardial Infarction) "pierwszy znaleziony" prowadził przez "Muscle
    Disorder"/"Musculoskeletal Disorder" (mięsień sercowy potraktowany jak
    zwykła tkanka mięśniowa), mimo że w tych samych danych istniała
    właściwa gałąź "Heart Disorder"/"Cardiovascular Disorder".

    GŁÓWNE kryterium wyboru gałęzi: podobieństwo embeddingowe
    (`term_embeddings.py`) między etykietą LIŚCIA (nie aktualnego węzła --
    cała ścieżka trzyma się tego, co faktycznie wyjaśniamy, żeby nie
    "dryfowała" krok po kroku) a etykietą każdego kandydata na rodzica.
    Wygrywa kandydat semantycznie najbliższy liściowi. Sprawdzone empirycznie
    modelem all-MiniLM-L6-v2: dla "Myocardial Infarction", "Heart Disorder"
    (sim=0.529) i "Non-Neoplastic Cardiovascular Disorder" (sim=0.443) biją
    "Non-Neoplastic Muscle Disorder" (sim=0.154) -- i, co ważne, też biją
    "Non-Neoplastic Thoracic Disorder" (sim=0.138), czyli szerszą kategorię,
    którą wcześniejsze kryterium (sibling_density, patrz niżej) wybierało
    błędnie tylko dlatego, że miała pod sobą więcej niezwiązanych chorób
    płuc z naszego zbioru.

    UWAGA: to kryterium NIE używa CHV (Consumer Health Vocabulary), mimo że
    CHV jest używane gdzie indziej w tym module (specificity_along_chain_with_chv,
    do samej WARTOŚCI specificity_score). To świadomy rozdział dwóch różnych
    decyzji -- "który rodzic jest trafny" (tu, embeddingi) i "jak daleko się
    wspinać, żeby było zrozumiałe" (tam, CHV). CHV jako słownik tylko dla
    medycyny po angielsku źle się generalizował na wybór gałęzi (promował
    kandydatów po popularności słowa/liczbie powiązanych cech w zbiorze, nie
    po trafności znaczeniowej) -- stąd ta zmiana tylko tutaj, nie w całym module.

    Jeśli podobieństwo embeddingowe jest remisem (rzadkie, głównie przy
    nieoznakowanych węzłach), rozstrzyga `sibling_density` -- liczba INNYCH
    cech z tego samego `leaf_curies` (czyli z naszego konkretnego zestawu
    danych), których przodkowie przechodzą przez tego kandydata. Jeśli i to
    jest remisem -- alfabetycznie po CURIE (domyślne zachowanie `min()` na
    wstępnie sortowanej liście kandydatów, bez dodatkowego kodu)."""
    full_parent_map = load_parent_map()

    per_leaf_levels: dict[str, list[list[str]]] = {}
    all_nodes: set[str] = set()
    leaves_reaching: dict[str, set[str]] = {}
    for leaf in leaf_curies:
        dist_from_leaf = {leaf: 0}
        levels = [[leaf]]
        frontier = [leaf]
        while frontier:
            next_frontier = []
            for node in frontier:
                for parent in full_parent_map.get(node, ()):
                    if parent not in dist_from_leaf:
                        dist_from_leaf[parent] = dist_from_leaf[node] + 1
                        next_frontier.append(parent)
            if next_frontier:
                levels.append(next_frontier)
            frontier = next_frontier
        per_leaf_levels[leaf] = levels
        all_nodes.update(dist_from_leaf)
        for node in dist_from_leaf:
            leaves_reaching.setdefault(node, set()).add(leaf)

    # sibling_density[node] = ile INNYCH cech z naszego zbioru ma `node` gdzieś
    # nad sobą -- pierwszy tie-break wyboru gałęzi, patrz docstring. Liść, z
    # którego aktualnie się wspinamy, zawsze sam siebie dolicza do każdego ze
    # swoich kandydatów na rodzica (trywialnie), ale to stała przesunięcia
    # jednakowa dla wszystkich kandydatów na danym rozgałęzieniu, więc nie
    # zmienia PORZĄDKU między nimi -- nie trzeba jej odejmować.
    sibling_density: dict[str, int] = {node: len(leaves) for node, leaves in leaves_reaching.items()}

    label_of = load_labels(all_nodes)
    embed_labels({label for label in label_of.values() if label})

    def embedding_sim(leaf_label: str | None, candidate_label: str | None) -> float:
        if not leaf_label or not candidate_label:
            return -1.0  # brak etykiety -> najgorszy możliwy wynik, nie crash
        return label_similarity(leaf_label, candidate_label)

    chains: dict[str, list[str]] = {}
    for leaf in per_leaf_levels:
        chain = [leaf]
        current = leaf
        leaf_label = label_of.get(leaf)
        while True:
            parents = full_parent_map.get(current, ())
            if not parents:
                break
            next_node = min(
                sorted(parents),
                key=lambda p: (
                    -embedding_sim(leaf_label, label_of.get(p)),
                    -sibling_density.get(p, 0),
                ),
            )
            # Węzeł z GENERIC_NODES (np. Group, Activity, owl:Thing) albo
            # bez żadnej etykiety w ogóle (BFO:*/IAO:0000030 -- pokazalibyśmy
            # użytkownikowi gołe CURIE) nic nie wnosi -- a skoro wspinamy
            # się w stronę coraz bardziej abstrakcyjnych pojęć, wszystko
            # POWYŻEJ niego jest co najmniej tak samo bezużyteczne. Ucinamy
            # łańcuch tutaj: ostatni dodany węzeł staje się efektywnym
            # korzeniem tej ścieżki -- nieważne, jak niski
            # target_specificity, wspinaczka nie pójdzie dalej.
            if is_generic_node(next_node) or label_of.get(next_node) is None:
                break
            chain.append(next_node)
            current = next_node
        chains[leaf] = chain

    return chains


def specificity_along_chain(chain: list[str]) -> list[float]:
    """specificity_score dla każdej pozycji w `chain` (ta sama formuła co w
    term_specificity.specificity_scores, tylko ograniczona do tego jednego
    zdeterminowanego łańcucha): chain[0] (liść) -> 1.0, chain[-1] (korzeń
    osiągalny z tego liścia) -> 0.0."""
    max_dist = len(chain) - 1
    if max_dist == 0:
        return [1.0]
    return [1.0 - i / max_dist for i in range(len(chain))]


def specificity_along_chain_with_chv(
    chain: list[str], label_of: dict[str, str], chv_scores: dict[str, float]
) -> list[float]:
    """Jak specificity_along_chain, ale dla każdego węzła, którego etykieta
    trafia w CHV (patrz chv_familiarity.py), podstawia 1 - familiarity
    zamiast czysto strukturalnej wartości -- również dla samego liścia
    (jeśli liść jest już powszechnie znanym słowem, nie trzeba się wspinać
    wyżej, mimo że strukturalnie liść ma zawsze specificity=1.0). Dla
    węzłów bez trafienia w CHV, które leżą MIĘDZY dwoma węzłami z
    trafieniem, wartość jest interpolowana liniowo między nimi (dla
    jednego węzła pośrodku to po prostu średnia arytmetyczna sąsiadów) --
    lepiej oddaje lokalne sąsiedztwo niż niezwiązana wartość strukturalna.
    Gdy kotwica CHV istnieje tylko z JEDNEJ strony (np. ogon łańcucha w
    stronę owl:Thing, albo liść bez własnego trafienia, gdy korzeń je ma),
    czysto strukturalne zgadywanie ignorowało tę jedyną znaną wartość w
    ogóle -- co dawało realny, zaobserwowany skok (BMXWAIST: liść i środek
    zgadywane strukturalnie na 1.000/0.500, korzeń realnie 0.732, więc
    sekwencja skakała w górę na samym końcu). Zamiast tego taki węzeł
    dostaje ŚREDNIĄ z zgadywania strukturalnego i tej jednej znanej
    kotwicy -- nie ignorujemy jedynego realnego sygnału, jaki mamy, nawet
    jeśli jest tylko z jednej strony. To nie wymusza pełnej monotoniczności
    (patrz niżej), tylko łagodzi różnicę między zgadywaniem a rzeczywistą
    wartością. Gdy nie ma kotwicy po ŻADNEJ stronie, zostaje czysty
    fallback strukturalny -- tam naprawdę nie mamy żadnego realnego
    sygnału do uśrednienia.
    Wynikowa sekwencja nie musi być monotoniczna -- to świadome: realna
    znajomość słowa nie rośnie liniowo z głębokością w ontologii (patrz
    plan, sekcja 5).

    UWAGA: ta funkcja NIE jest używana do wyboru gałęzi (to robi
    ancestor_chains, embeddingami) -- tylko do policzenia samej WARTOŚCI
    specificity_score na już wybranej ścieżce."""
    structural = specificity_along_chain(chain)
    chv_values: list[float | None] = []
    for curie in chain:
        label = label_of.get(curie)
        fam = chv_familiarity(label, chv_scores) if label and not is_generic_node(curie) else None
        chv_values.append(1.0 - fam if fam is not None else None)

    anchors = [i for i, v in enumerate(chv_values) if v is not None]
    scores = list(chv_values)
    for i, value in enumerate(chv_values):
        if value is not None:
            continue
        before = max((a for a in anchors if a < i), default=None)
        after = min((a for a in anchors if a > i), default=None)
        if before is not None and after is not None:
            frac = (i - before) / (after - before)
            scores[i] = chv_values[before] + frac * (chv_values[after] - chv_values[before])
        elif before is not None:
            scores[i] = (structural[i] + chv_values[before]) / 2
        elif after is not None:
            scores[i] = (structural[i] + chv_values[after]) / 2
        else:
            scores[i] = structural[i]
    return scores


def climb_to_specificity(leaf_curies: set[str], target_specificity: float) -> dict[str, str]:
    """Dla każdego liścia: CURIE osiągnięty po wspinaczce po jego
    zdeterminowanym łańcuchu (patrz ancestor_chains -- wybór gałęzi
    embeddingami) aż specificity_score (najpierw z CHV przez dopasowanie
    tekstowe etykiety, w przeciwnym razie strukturalny -- patrz
    specificity_along_chain_with_chv) spadnie do/poniżej
    `target_specificity` (1.0 -> zostaje na liściu, 0.0 -> idzie do
    korzenia)."""
    chv_scores = load_chv_scores()
    chains = ancestor_chains(leaf_curies)
    label_of = load_labels({c for chain in chains.values() for c in chain})

    reached: dict[str, str] = {}
    for leaf, chain in chains.items():
        scores = specificity_along_chain_with_chv(chain, label_of, chv_scores)
        reached[leaf] = next(
            (curie for curie, score in zip(chain, scores) if score <= target_specificity),
            chain[-1],
        )
    return reached


def load_parent_labels(curies: list[str]) -> dict[str, str]:
    """Dla każdego CURIE terminu ontologicznego: etykieta jego bezpośredniego
    rodzica (is_a) wg tej samej, sterowanej embeddingami ścieżki co
    ancestor_chains, używana jako klucz grupowania jeden poziom wyżej."""
    chains = ancestor_chains(set(curies))
    reached = {c: chain[1] for c, chain in chains.items() if len(chain) > 1}
    label_of = load_labels(set(reached.values()))
    return {child: label_of[parent] for child, parent in reached.items() if parent in label_of}


def build_feature_groups(
    feature_vars: list[str], tables: list[str], target_specificity: float = 1.0
) -> dict[str, str]:
    """zmienna -> etykieta grupy używana do agregacji wartości SHAP: etykieta
    pierwszego przodka na ścieżce do korzenia, którego specificity_score
    spadł do/poniżej target_specificity (target_specificity=1.0: etykieta
    samego terminu/liścia, bez grupowania; 0.0: korzeń); jeśli osiągnięty
    węzeł nie ma własnej etykiety w ontology_labels.tsv (np. owl:Thing,
    IAO:0000030), użyty jest jego CURIE -- NIE etykieta liścia, żeby nie
    zamaskować tego, że wspinaczka faktycznie dotarła gdzie indziej; a jeśli
    nie ma mapowania -- sama nazwa zmiennej."""
    mappings = load_variable_mappings(tables)
    curies = {m.term_curie for v, m in mappings.items() if v in feature_vars}
    reached = climb_to_specificity(curies, target_specificity)
    label_of = load_labels(set(reached.values()))

    groups: dict[str, str] = {}
    for var in feature_vars:
        mapping = mappings.get(var)
        if mapping is None:
            groups[var] = var
        else:
            reached_curie = reached.get(mapping.term_curie, mapping.term_curie)
            groups[var] = label_of.get(reached_curie, reached_curie)
    return groups


if __name__ == "__main__":
    tables = ["DEMO_J", "BMX_J", "BPX_J", "HDL_J", "TCHOL_J", "SMQ_J", "PAQ_J"]
    feature_vars = [
        "RIAGENDR", "RIDAGEYR", "RIDRETH3", "INDFMPIR", "DMDEDUC2",
        "BMXBMI", "BMXWAIST", "BPXSY1", "BPXDI1",
        "LBDHDD", "LBXTC", "SMQ020", "PAQ605", "PAQ620", "PAQ650", "PAQ665",
    ]
    groups = build_feature_groups(feature_vars, tables)
    for var, group in groups.items():
        print(f"{var:10s} -> {group}")
