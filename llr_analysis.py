
!pip install unidecode
!pip install -q spacy unidecode
!python -m spacy download it_core_news_sm

from collections import Counter
import math
import os
import re
import pandas as pd
import spacy
from nltk import bigrams
from nltk.probability import FreqDist

# Caricamento modello spaCy disabilitando parser e ner per maggiore velocità
nlp = spacy.load("it_core_news_sm", disable=["parser", "ner"])
# Aggiungiamo il sentencizer per poter utilizzare doc.sents senza caricare il parser completo
nlp.add_pipe('sentencizer')

BASE_DIR = "/content/drive/MyDrive/corpus orientamenti politici/M5S.csv"
TEXT_COL = "text"
DATE_COL = "date"

min_freq = 15

from collections import Counter
import math
import os
import re
import pandas as pd

TEXT_COL = "text"
DATE_COL = "date"

min_freq = 15  # soglia del confronto tra governi (il confronto tra partiti usa MIN_FREQ)

# Inizio incluso, fine esclusa
PERIODI = {
    "Conte I": ("2018-06-01", "2019-09-05"),
    "Conte II": ("2019-09-05", "2021-02-13"),
    "Draghi": ("2021-02-13", "2022-10-23"),
}

CONFRONTI_PARTITI = [("M5S", "Lega"), ("M5S", "PD"), ("Lega", "PD")]

CORPORA = {
    "M5S": "corpora/movimento_5_stelle.csv",
    "PD": "corpora/partito_democratico.csv",
    "Lega":"corpora/lega.csv",
}
# ============================================================
# 1. FUNZIONI
# ============================================================

def pulisci_testo(testo):
    """Minuscole, senza punteggiatura, numeri e underscore; conserva gli accenti."""
    return " ".join(re.sub(r"[^\w\s]|[\d_]", " ", testo.lower()).split())


def conta_unigrammi_spacy(text_series, batch_size=256):
    """Restituisce le frequenze dei lemmi e il numero totale di token validi."""
    freq = Counter()
    testi = map(pulisci_testo, text_series.dropna().astype(str))

    for doc in nlp.pipe(testi, batch_size=batch_size):
        # Solo token alfabetici di almeno due caratteri
        freq.update(t.lemma_.lower() for t in doc if len(t) > 1 and t.is_alpha)

    return freq, sum(freq.values())


def llr_word(k1, k2, N1, N2):
    """Log-Likelihood Ratio di una parola con frequenza k1 e k2 in corpora di N1 e N2 token."""
    totale = k1 + k2

    if N1 <= 0 or N2 <= 0 or totale == 0:
        return 0.0

    return 2.0 * sum(
        k * math.log(k / (totale * N / (N1 + N2)))
        for k, N in ((k1, N1), (k2, N2))
        if k > 0
    )


def confronta(corpus_a, corpus_b, soglia):
    """Per ogni lemma sopra soglia: frequenze assolute, frequenze ogni 10.000 token e LLR."""
    (freq_a, N_a), (freq_b, N_b) = corpus_a, corpus_b

    if N_a == 0 or N_b == 0:
        return

    for lemma in set(freq_a) | set(freq_b):
        k_a, k_b = freq_a[lemma], freq_b[lemma]

        if k_a + k_b >= soglia:
            yield (lemma, k_a, k_b, k_a / N_a * 10000, k_b / N_b * 10000,
                   llr_word(k_a, k_b, N_a, N_b))


# ============================================================
# 2. FREQUENZE PER PARTITO E GOVERNO (un solo passaggio spaCy)
# ============================================================

dati = {}

for partito, percorso in CORPORA.items():

    print(f"\nElaborazione corpus: {partito}")

    # usecols genera un errore se una delle due colonne manca
    df = pd.read_csv(percorso, usecols=[TEXT_COL, DATE_COL], low_memory=False)
    date = pd.to_datetime(df[DATE_COL], errors="coerce")

    dati[partito] = {}

    for periodo, (inizio, fine) in PERIODI.items():
        mask = date.between(pd.Timestamp(inizio), pd.Timestamp(fine), inclusive="left")
        freq, N = conta_unigrammi_spacy(df.loc[mask, TEXT_COL])
        dati[partito][periodo] = (freq, N)

        print(f"{periodo}: {N} token validi ({len(freq)} lemmi distinti)")


# ============================================================
# 3. CONFRONTO TRA GOVERNI (delta > 0: il lemma aumenta)
# ============================================================

governi = list(PERIODI)

df_risultati = pd.DataFrame([
    {
        "corpus": partito, "governo_da": g1, "governo_a": g2, "lemma": lemma,
        "freq_da": k1, "freq_a": k2, "freq_rel_da": rel1, "freq_rel_a": rel2,
        "llr": llr, "delta": rel2 - rel1,
    }
    for partito in CORPORA
    for g1, g2 in zip(governi, governi[1:])
    for lemma, k1, k2, rel1, rel2, llr in confronta(
        dati[partito][g1], dati[partito][g2], min_freq
    )
]).sort_values(["corpus", "governo_da", "delta"], ascending=[True, True, False])

print("\nPrimi risultati:")
display(df_risultati.head(20))

# Primi 50 lemmi in aumento per LLR, per corpus e passaggio di governo
emerging = (
    df_risultati.query("llr > 10 and delta > 0")
    .sort_values(["corpus", "governo_da", "llr"], ascending=[True, True, False])
    .groupby(["corpus", "governo_da", "governo_a"])
    .head(50)
)

print("\nLemmi emergenti:")
display(emerging)


# ============================================================
# 4. CONFRONTO TRA PARTITI (delta > 0: più frequente in A)
# ============================================================

df_partiti = pd.DataFrame([
    {
        "confronto": f"{a} vs {b}", "periodo": periodo, "corpus_a": a, "corpus_b": b,
        "lemma": lemma, "freq_a": k_a, "freq_b": k_b,
        "freq_rel_a": rel_a, "freq_rel_b": rel_b, "llr": llr, "delta": rel_a - rel_b,
        "direzione": (
            f"Più frequente in {a}" if rel_a > rel_b
            else f"Più frequente in {b}" if rel_a < rel_b
            else "Frequenza equivalente"
        ),
    }
    for periodo in PERIODI
    for a, b in CONFRONTI_PARTITI
    for lemma, k_a, k_b, rel_a, rel_b, llr in confronta(
        dati[a][periodo], dati[b][periodo], MIN_FREQ
    )
]).sort_values(["periodo", "confronto", "llr"], ascending=[True, True, False])

# Prime 50 parole per periodo, confronto e direzione
top_partiti = (
    df_partiti
    .sort_values("llr", ascending=False)
    .groupby(["periodo", "confronto", "direzione"])
    .head(50)
)

print("\nPRINCIPALI PAROLE DISTINTIVE TRA I PARTITI")
display(top_partiti)


# ============================================================
# 5. PAROLE DISTINTIVE DEL M5S RISPETTO A LEGA E PD
# ============================================================

def distintive_m5s(altro):
    """Lemmi più frequenti nel M5S che in `altro`, con LLR sopra soglia."""
    return df_partiti[
        (df_partiti["confronto"] == f"M5S vs {altro}") &
        (df_partiti["direzione"] == "Più frequente in M5S") &
        (df_partiti["llr"] >= LLR_THRESHOLD)
    ]


m5s_distintive = pd.merge(
    distintive_m5s("Lega"), distintive_m5s("PD"),
    on=["periodo", "lemma"], suffixes=("_vs_Lega", "_vs_PD")
)

# Il minimo tra i due confronti è un criterio prudenziale
for misura in ["llr", "delta"]:
    m5s_distintive[f"{misura}_min"] = m5s_distintive[
        [f"{misura}_vs_Lega", f"{misura}_vs_PD"]
    ].min(axis=1)

m5s_distintive = m5s_distintive.sort_values(
    ["periodo", "llr_min"], ascending=[True, False]
)

print("\nPAROLE PIÙ DISTINTIVE DEL M5S")
display(m5s_distintive)


# ============================================================
# 6. ESPORTAZIONE
# ============================================================

dir_governi = "risultati"
dir_partiti = os.path.dirname(CORPORA["M5S"])
os.makedirs(dir_governi, exist_ok=True)

for cartella, nome, tabella in [
    (dir_governi, "risultati_llr_unigrammi_tutti", df_risultati),
    (dir_governi, "emerging_words_unigrammi_tutti", emerging),
    (dir_partiti, "llr_unigrammi_confronto_partiti", df_partiti),
    (dir_partiti, "llr_unigrammi_top_partiti", top_partiti),
    (dir_partiti, "llr_unigrammi_parole_distintive_M5S", m5s_distintive),
]:
    tabella.to_csv(os.path.join(cartella, f"{nome}.csv"), index=False)

print(f"\nCSV salvati in: {dir_governi} e {dir_partiti}")