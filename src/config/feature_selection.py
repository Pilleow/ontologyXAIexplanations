# Które zmienne NHANES wchodzą do modelu jako cechy, etykieta cukrzycy i braki danych.

FEATURE_TABLES = [
    "DEMO_J", "BMX_J", "BPX_J", "HDL_J", "TCHOL_J", "SMQ_J", "PAQ_J",
    "MCQ_J", "KIQ_U_J", "CDQ_J", "DPQ_J", "BPQ_J", "OSQ_J",
    "BIOPRO_J", "DBQ_J", "PFQ_J", "ALQ_J", "TRIGLY_J",
]

FEATURE_VARS = [
    "RIAGENDR",   # płeć
    "RIDAGEYR",   # wiek w latach
    "RIDRETH3",   # rasa/pochodzenie etniczne
    "INDFMPIR",   # stosunek dochodu rodziny do progu ubóstwa
    "DMDEDUC2",   # poziom wykształcenia, dorośli
    "BMXBMI",     # wskaźnik masy ciała (BMI)
    "BMXWAIST",   # obwód talii
    "BPXSY1",     # ciśnienie skurczowe
    "BPXDI1",     # ciśnienie rozkurczowe
    "LBDHDD",     # cholesterol HDL
    "LBXTC",      # cholesterol całkowity
    "SMQ020",     # czy kiedykolwiek wypalił(a) 100 papierosów
    "PAQ605",     # intensywna aktywność w pracy
    "PAQ620",     # umiarkowana aktywność w pracy
    "PAQ650",     # intensywna aktywność rekreacyjna
    "PAQ665",     # umiarkowana aktywność rekreacyjna
    "MCQ010",     # astma kiedykolwiek
    "MCQ040",     # atak astmy w ostatnich 12 mies.
    "KIQ026",     # kamienie nerkowe kiedykolwiek
    "KIQ029",     # kamień nerkowy w ostatnich 12 mies.
    "MCQ092",     # transfuzja krwi kiedykolwiek
    "MCQ160B",    # niewydolność serca
    "MCQ160C",    # choroba wieńcowa
    "MCQ160D",    # dusznica bolesna
    "MCQ160G",    # rozedma płuc
    "MCQ160K",    # przewlekłe zapalenie oskrzeli
    "MCQ203",     # żółtaczka
    "CDQ001",     # ból/dyskomfort w klatce piersiowej
    "CDQ010",     # duszność przy wchodzeniu pod górę/szybkim chodzeniu
    "DPQ010",     # PHQ-9: mało zainteresowania/przyjemności
    "DPQ020",     # PHQ-9: smutek/depresja/bezradność
    "BPQ020",     # nadciśnienie
    "BPQ080",     # wysoki cholesterol
    "OSQ060",     # osteoporoza
    "MCQ160E",    # zawał serca
    "MCQ160N",    # dna moczanowa

    # BIOPRO_J -- profil biochemiczny krwi
    "LBXSAL",     # albumina w surowicy
    "LBXSBU",     # azot mocznikowy (BUN)
    "LBXSUA",     # kwas moczowy (urate)
    "LBXSATSI",   # ALT (alanine aminotransferase)
    "LBXSTR",     # trójglicerydy (profil biochemiczny, nie na czczo)
    "LBXSASSI",   # AST (aspartate aminotransferase)
    "LBXSGB",     # globulina w surowicy
    "LBXSTB",     # bilirubina całkowita
    "LBXSTP",     # białko całkowite
    "LBXSPH",     # fosfor
    "LBXSCA",     # wapń całkowity
    "LBXSC3SI",   # wodorowęglany
    "LBXSAPSI",   # fosfataza alkaliczna
    "LBXSGTSI",   # gamma-glutamylotranspeptydaza (GGT)
    "LBXSKSI",    # potas
    "LBXSOSSI",   # osmolalność
    "LBXSCLSI",   # chlorki
    "LBXSNASI",   # sód
    "LBXSLDSI",   # dehydrogenaza mleczanowa (LDH)
    "LBXSCK",     # kinaza kreatynowa (CPK)

    # TRIGLY_J -- panel lipidowy NA CZCZO (osobna podpróbka od BIOPRO_J)
    "LBXTR",      # trójglicerydy na czczo

    # DBQ_J -- dieta
    "DBQ223A",    # pije pełne/zwykłe mleko (bieżąca dieta)
    "DBQ223D",    # pije mleko odtłuszczone (bieżąca dieta)
    "DBQ223E",    # pije mleko sojowe (bieżąca dieta)
    "DBQ370",     # czy szkoła dziecka serwuje obiady szkolne
    "CBQ611",     # czy próbował(a) planu dietetycznego "MyPlate"
    # DBQ073A-E (typ mleka w niemowlęctwie), DBD055, DBD030 USUNIĘTE: to pytania
    # z modułu dla małych dzieci -- 0 nie-NaN wartości w całym zbiorze dorosłych
    # z etykietą cukrzycy (zweryfikowane empirycznie, nie zgadywane).

    # PFQ_J -- funkcjonowanie fizyczne
    "PFQ061B",    # trudność: przejście 1/4 mili
    "PFQ061C",    # trudność: wejście po 10 schodach
    "PFQ061G",    # trudność: przygotowywanie posiłków
    "PFQ061J",    # trudność: wstawanie i kładzenie się do łóżka
    "PFQ061M",    # trudność: stanie przez dłuższy czas
    "PFQ061O",    # trudność: sięganie nad głowę
    "PFQ061Q",    # trudność: wychodzenie do kina/na wydarzenia
    "PFQ061S",    # trudność: aktywność rekreacyjna w domu

    # DEMO_J -- dodatkowe dane demograficzne/społeczno-ekonomiczne
    "DMDMARTL",   # stan cywilny
    "DMDBORN4",   # kraj urodzenia
    "RIDEXPRG",   # status ciąży w trakcie badania
    "DMDHREDZ",   # poziom wykształcenia głowy gospodarstwa domowego
    "DMDHRMAZ",   # stan cywilny głowy gospodarstwa domowego
    "INDHHIN2",   # roczny dochód gospodarstwa domowego
    "DMDYRSUS",   # liczba lat zamieszkania w USA
    "DMDHSEDZ",   # poziom wykształcenia małżonka/partnera głowy gospodarstwa
    "DMDHHSZB",   # liczba dzieci 6-17 lat w gospodarstwie domowym

    # BMX_J -- dodatkowe pomiary antropometryczne
    "BMXHIP",     # obwód bioder
    "BMXARMC",    # obwód ramienia
    # BMXHEAD (obwód głowy) USUNIĘTE: pomiar tylko dla małych dzieci -- 0 nie-NaN
    # wartości w zbiorze dorosłych z etykietą (zweryfikowane empirycznie).

    # BPX_J
    "BPXPULS",    # tętno regularne/nieregularne

    # KIQ_U_J -- dodatkowe pytania o funkcję nerek/pęcherza
    "KIQ005",     # jak często nietrzymanie moczu
    "KIQ042",     # wyciek moczu podczas aktywności fizycznej
    "KIQ480",     # ile razy w nocy oddaje mocz (nykturia)

    # CDQ_J -- lokalizacja bólu w klatce piersiowej/ramieniu
    "CDQ009A",    # ból w prawym ramieniu
    "CDQ009B",    # ból w prawej klatce piersiowej
    "CDQ009C",    # ból w szyi
    "CDQ009D",    # ból w górnej części mostka
    "CDQ009E",    # ból w dolnej części mostka
    "CDQ009F",    # ból w lewej klatce piersiowej
    "CDQ009G",    # ból w lewym ramieniu
    "CDQ009H",    # ból w nadbrzuszu

    # DPQ_J -- pozostałe pozycje skali PHQ-9
    "DPQ030",     # problemy ze snem
    "DPQ040",     # zmęczenie/mało energii
    "DPQ050",     # słaby apetyt lub przejadanie się
    "DPQ060",     # poczucie bycia kimś złym/porażką
    "DPQ070",     # trudności z koncentracją
    "DPQ090",     # myśli, że lepiej by było nie żyć

    # BPQ_J
    "BPD035",     # wiek, kiedy powiedziano o nadciśnieniu
    "BPQ030",     # nadciśnienie stwierdzone 2+ razy
    "BPQ060",     # czy kiedykolwiek badano cholesterol

    # MCQ_J -- wiek diagnozy (towarzyszące istniejącym "czy kiedykolwiek") i nowe schorzenia
    "MCD180B",    # wiek diagnozy: niewydolność serca
    "MCD180C",    # wiek diagnozy: choroba wieńcowa
    "MCD180D",    # wiek diagnozy: dusznica bolesna
    "MCD180E",    # wiek diagnozy: zawał serca
    "MCD180F",    # wiek diagnozy: udar
    "MCD180G",    # wiek diagnozy: rozedma płuc
    "MCD180L",    # wiek diagnozy: choroba wątroby
    "MCD180N",    # wiek diagnozy: dna moczanowa
    "MCD180A",    # wiek diagnozy: artretyzm
    "MCQ170K",    # czy wciąż ma przewlekłe zapalenie oskrzeli
    "MCQ170L",    # czy wciąż ma chorobę wątroby
    "MCQ170M",    # czy wciąż ma problem z tarczycą
    "MCQ510A",    # choroba wątroby: stłuszczenie wątroby
    "MCQ510B",    # choroba wątroby: zwłóknienie
    "MCQ510C",    # choroba wątroby: marskość
    "MCQ510D",    # choroba wątroby: wirusowe zapalenie
    "MCQ510E",    # choroba wątroby: autoimmunologiczne zapalenie
    "MCQ510F",    # choroba wątroby: inna
    "MCQ560",     # czy miał(a) operację pęcherzyka żółciowego
    "MCQ520",     # ból brzucha w ostatnich 12 miesiącach
    "MCQ206",     # wiek diagnozy żółtaczki
    "MCD093",     # rok transfuzji krwi
    # RHD018, MCQ151, MCQ149 USUNIĘTE: moduł zdrowia reprodukcyjnego dla
    # młodzieży -- 0 nie-NaN wartości w zbiorze dorosłych z etykietą (zweryfikowane).

    # ALQ_J -- alkohol
    "ALQ121",     # jak często pije alkohol (ostatnie 12 mies.)
    "ALQ130",     # śr. liczba drinków dziennie (ostatnie 12 mies.)

    # OSQ_J -- dodatkowe (bez serii powtórzeń złamań 2.-5. razu -- do decyzji później)
    "OSQ150",     # czy rodzicom powiedziano o osteoporozie
    "OSQ120A",    # inne złamania
    "OSQ140Q",    # jak długo brał(a) prednizon/kortyzon
    "OSQ130",     # czy kiedykolwiek brał(a) prednizon/kortyzon codziennie
    "OSQ160A",    # matce powiedziano o osteoporozie
    "OSQ160B",    # ojcu powiedziano o osteoporozie
]

# Zmienne typu "checkbox" z pytań wielokrotnego wyboru (np. "którego mleka pijesz:
# A, B, C, D, E" -- każda litera to inna zmienna z JEDNYM możliwym kodem, oznaczającym
# "zaznaczone"; brak zaznaczenia to NaN, nie odmowa odpowiedzi). Mają tylko jedną
# możliwą wartość nie-NaN, więc HistGradientBoostingClassifier nie potrafi ich binować
# (potrzebuje >=2 różnych wartości) -- zamieniane w features.py na 0/1 (1=zaznaczone,
# 0=nie zaznaczone), zamiast przechodzić przez zwykły fallback brakujących danych.
# Uwaga: nawet "pierwsza" litera serii (A) bywa w praktyce też czystym checkboxem
# (kod odmowy istnieje teoretycznie, ale jest tak rzadki, że przy danym podziale
# train/test może zniknąć z próbki -- zaobserwowane empirycznie dla CDQ009A,
# MCQ510A, DBQ223A), więc cała seria łącznie z A jest tu, dla odporności na split.
PRESENCE_VARS = [
    "DBQ223A", "DBQ223D", "DBQ223E",
    "CDQ009A", "CDQ009B", "CDQ009C", "CDQ009D", "CDQ009E", "CDQ009F", "CDQ009G", "CDQ009H",
    "MCQ510A", "MCQ510B", "MCQ510C", "MCQ510D", "MCQ510E", "MCQ510F",
    "OSQ160A", "OSQ160B",
]

LABEL_VAR = "LBXGH"
DIABETES_THRESHOLD = 6.5  # HbA1c >= 6.5%, próg ADA

# NHANES: 7/9 (lub 77/99, 777/999, itd. -- różna liczba cyfr w zależności od zakresu
# odpowiedzi) = "Odmowa"/"Nie wiem" -> traktowane jako braki danych. Sprawdzone
# empirycznie w external/NHANES-metadata/metadata/nhanes_variables_codebooks.tsv dla
# każdej zmiennej -- nie zgadywane. Zmienne pomiarowe/laboratoryjne i checkboxy
# wielokrotnego wyboru (np. CDQ009B-H, MCQ510B-F, DBQ073B-E) nie mają własnego kodu
# odmowy -- brak = brak zaznaczenia, nie "odmówił odpowiedzi".
MISSING_CODES = {
    "DMDEDUC2": [7, 9],
    "SMQ020": [7, 9],
    "PAQ605": [7, 9],
    "PAQ620": [7, 9],
    "PAQ650": [7, 9],
    "PAQ665": [7, 9],
    "MCQ010": [7, 9],
    "MCQ040": [7, 9],
    "KIQ026": [7, 9],
    "KIQ029": [7, 9],
    "MCQ092": [7, 9],
    "MCQ160B": [7, 9],
    "MCQ160C": [7, 9],
    "MCQ160D": [7, 9],
    "MCQ160G": [7, 9],
    "MCQ160K": [7, 9],
    "MCQ203": [7, 9],
    "CDQ001": [7, 9],
    "CDQ010": [7, 9],
    "DPQ010": [7, 9],
    "DPQ020": [7, 9],
    "BPQ020": [7, 9],
    "BPQ080": [7, 9],
    "OSQ060": [7, 9],
    "MCQ160E": [7, 9],
    "MCQ160N": [7, 9],
    "PFQ061B": [7, 9],
    "PFQ061C": [7, 9],
    "PFQ061G": [7, 9],
    "PFQ061J": [7, 9],
    "PFQ061M": [7, 9],
    "PFQ061O": [7, 9],
    "PFQ061Q": [7, 9],
    "PFQ061S": [7, 9],
    "DBQ073A": [77, 99],
    "DBD055": [777777, 999999],
    "DBQ370": [7, 9],
    "DBD030": [777777, 999999],
    "CBQ611": [7, 9],
    "DMDMARTL": [77, 99],
    "DMDBORN4": [77, 99],
    "DMDHREDZ": [7, 9],
    "DMDHRMAZ": [77, 99],
    "INDHHIN2": [77, 99],
    "DMDYRSUS": [77, 99],
    "DMDHSEDZ": [7, 9],
    "KIQ005": [7, 9],
    "KIQ042": [7, 9],
    "KIQ480": [7, 9],
    "DPQ030": [7, 9],
    "DPQ040": [7, 9],
    "DPQ050": [7, 9],
    "DPQ060": [7, 9],
    "DPQ070": [7, 9],
    "DPQ090": [7, 9],
    "BPD035": [777, 999],
    "BPQ030": [7, 9],
    "BPQ060": [7, 9],
    "MCD180A": [77777, 99999],
    "MCD180B": [77777, 99999],
    "MCD180C": [77777, 99999],
    "MCD180D": [77777, 99999],
    "MCD180E": [77777, 99999],
    "MCD180F": [77777, 99999],
    "MCD180G": [77777, 99999],
    "MCD180L": [77777, 99999],
    "MCD180N": [77777, 99999],
    "MCQ170K": [7, 9],
    "MCQ170L": [7, 9],
    "MCQ170M": [7, 9],
    "MCQ560": [7, 9],
    "MCQ520": [7, 9],
    "MCQ206": [777, 999, 77777, 99999],
    "MCQ151": [77, 99],
    "MCQ149": [7, 9],
    "MCD093": [7, 9],
    "RHD018": [7777, 9999],
    "ALQ121": [77, 99],
    "ALQ130": [77, 99, 777, 999],
    "OSQ150": [7, 9],
    "OSQ120A": [7, 9],
    "OSQ140Q": [777, 999],
    "OSQ130": [7, 9],
    "OSQ160A": [7, 9],
}
