# Ręczne poprawki ponad automatycznym mapowaniem ontologicznym.

# Węzły zbyt ogólne/organizacyjne, przez które wspinaczka nie powinna
# przechodzić (patrz src/fix_mappings.py i historia commitów po uzasadnienia).
#
# Dodane 2026-12-02, po porównaniu wyjaśnień ze starych 36 cech vs nowych 132 cech:
# nowe cechy laboratoryjne (profil biochemiczny) wspinają się przez dwie dodatkowe
# kategorie węzłów zbyt ogólnych, żeby były użyteczne w wyjaśnieniu:
#   1. Wewnętrzne kategorie kuratorskie ontologii -- nazwa węzła opisuje strukturę
#      organizacyjną samej ontologii, nie realny koncept medyczny (np. "Protein,
#      Organized by Function", "Other Anatomic Concept" -- "Other X" to typowy
#      kosz na rzeczy nie dopasowane do żadnej innej kategorii).
#   2. Pojęcia abstrakcyjne bez treści zdrowotnej -- np. "Gene Product",
#      "Physical Property", "Inorganic Chemical" -- strukturalnie prawdziwe
#      (chlorki/sód SĄ związkami nieorganicznymi), ale nic nie mówią czytelnikowi
#      o ryzyku cukrzycy. To samo rozumowanie co przy "Quantitative Concept":
#      czytelność etykiety może przeważyć nad strukturalną poprawnością.
# Świadomie NIE dodano "Disease, Disorder or Finding" mimo podobnego wzorca nazwy
# ("X, Y or Z") -- to już sprawdzony, użyteczny punkt zatrzymania (np. MCQ160E),
# a nie wewnętrzny kosz kuratorski.
GENERIC_NODES: set[str] = {
    "NCIT:C43359",  # Group
    "NCIT:C43431",  # Activity
    "EFO:0001444",  # measurement
    "owl:Thing",
    "EFO:0000001",  # experimental factor
    "NCIT:C20189",  # Property or Attribute
    "NCIT:C20181",  # Conceptual Entity
    "NCIT:C70766",  # Quantitative Concept
    "NCIT:C26548",  # Gene Product
    "NCIT:C20027",  # Protein, Organized by Function
    "NCIT:C20030",  # Protein, Organized by Location
    "NCIT:C20130",  # Protein Family
    "NCIT:C158424", # Physical Property
    "NCIT:C579",    # Inorganic Chemical
    "NCIT:C1913",   # Drug or Chemical by Structure
    "NCIT:C1908",   # Drug, Food, Chemical or Biomedical Material
    "NCIT:C33904",  # Other Anatomic Concept
    "NCIT:C36295",  # Other Finding
    "NCIT:C16203",  # Clinical or Research Activity
    "NCIT:C25218",  # Intervention or Procedure
    # Dodane 2026-12-02, drugi przegląd: ten sam wzorzec co Group/Activity --
    # pospolite słowo ze szkoły, CHV ocenia je jako BARDZIEJ rozpoznawalne niż
    # sama etykieta liścia (Element: familiarity 0.704 > Sodium 0.658 > Potassium
    # 0.586; Mineral: 0.781), więc algorytm "chce" się tam wspinać mimo zerowej
    # treści zdrowotnej w kontekście wyjaśnienia ryzyka cukrzycy.
    "NCIT:C1940",   # Element
    "NCIT:C656",    # Mineral
    # Dodane 2026-12-03, piąty przegląd (przy target_specificity=0.1): kolejna
    # fala kategorii metodologicznych/organizacyjnych -- żadna z nich nie ma
    # trafienia w CHV (sprawdzone), więc to czyste zgadywanie strukturalne, nie
    # realna kotwica. "Disorder by Site" to ten sam wzorzec "X by Y" co już
    # zablokowane "Protein, Organized by Function" -- organizacja kuratorska,
    # nie realny koncept. Świadomie NIE dodano "Disease, Disorder or Finding"
    # (NCIT:C7057) mimo podobnego wyglądu nazwy -- to jedyny węzeł w tej
    # okolicy z realnym trafieniem w CHV (familiarity=1.0, słowo "choroba"),
    # używany w 29 łańcuchach, sprawdzony i zostawiony już dwa razy wcześniej.
    "NCIT:C18020",  # Diagnostic Procedure
    "NCIT:C3367",   # Finding
    "NCIT:C25294",  # Laboratory Procedure
    "NCIT:C2991",   # Disease or Disorder
    "NCIT:C27551",  # Disorder by Site
}

# zmienna -> (CURIE, etykieta), gdy automatyczne mapowanie (text2term) było
# błędne/puste -- zweryfikowane przez src/fix_mappings.py.
MANUAL_OVERRIDES: dict[str, tuple[str, str]] = {
    "CDQ001": ("NCIT:C38665", "Chest Pain"),
    "BPQ080": ("NCIT:C37967", "Hypercholesterolemia"),
    "MCQ160E": ("NCIT:C27996", "Myocardial Infarction"),
    "MCQ160N": ("EFO:0004274", "gout"),
    "RIDAGEYR": ("NCIT:C25150", "Age"),
    "PAQ650": ("NCIT:C39773", "Strenuous Exercise"),
    "PAQ665": ("NCIT:C39772", "Moderate Exercise"),
    "RIDRETH3": ("NCIT:C17049", "Race"),
    "INDFMPIR": ("NCIT:C41150", "Income"),
    "BPXSY1": ("NCIT:C25298", "Systolic Blood Pressure"),
    "BPXDI1": ("NCIT:C25299", "Diastolic Blood Pressure"),
    "PAQ605": ("NCIT:C39773", "Strenuous Exercise"),
    "SMQ020": ("NCIT:C18270", "Cigarette Smoking"),
    "CDQ010": ("EFO:0009727", "shortness of breath"),
    "DPQ010": ("NCIT:C3673", "Anhedonia"),
    "DPQ020": ("NCIT:C117199", "Depressed Mood"),
    "KIQ029": ("EFO:0004253", "nephrolithiasis"),
    "OSQ060": ("NCIT:C3298", "Osteoporosis"),
}
