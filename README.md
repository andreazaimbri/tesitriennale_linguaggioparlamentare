# tesitriennale_linguaggioparlamentare
Analisi NLP su ItaParlCorpus, XVIIII legislatura.

I corpora dei partiti sono in formato .csv e si basano sul lavoro di Cova, Joshua. “A New Database for Italian Parliamentary Speeches: Introducing the ItaParlCorpus Dataset.” Italian Political Science Review/Rivista Italiana di Scienza Politica 55, no. 1 (2025): 77–86. https://doi.org/10.1017/ipo.2025.6.

1. Log-Likelihood Ratio

Notebook: analisi_llr.ipynb. Confronta la frequenza dei lemmi tra governi (Conte I, Conte II, Draghi) e tra partiti (M5S, Lega, PD).


risultati_llr_unigrammi_tutti.csv	Frequenze, LLR e variazione dei lemmi tra un governo e il successivo, per ogni partito
emerging_words_unigrammi_tutti.csv	Lemmi il cui uso aumenta in modo più marcato nel passaggio da un governo all'altro
llr_unigrammi_confronto_partiti.csv	Frequenze e LLR dei lemmi nei confronti tra coppie di partiti, per governo
llr_unigrammi_top_partiti.csv	Prime 50 parole per LLR in ciascun confronto, governo e direzione
llr_unigrammi_parole_distintive_M5S.csv	Parole che il M5S usa più sia della Lega sia del PD
2. Word2Vec

Notebook: analisi_word2vec.ipynb. Studia il cambiamento di significato delle parole nel linguaggio del M5S tra i tre periodi.

vicini_semantici_M5S.csv	Le 15 parole più vicine a ogni parola di interesse, per periodo
confronto_vicini_semantici_M5S.csv	Vicini in comune tra due periodi e relativo indice di Jaccard
contesti_parole_M5S.csv	Esempi di frasi in cui compaiono le parole analizzate
cosine_similarity_M5S_tre_periodi.csv	Similarità tra i vettori di una stessa parola in periodi diversi
cosine_similarity_parole_interesse_M5S.csv	Similarità tra periodi per le sole parole di interesse
parole_con_maggiore_cambiamento_semantico_M5S.csv	Parole ordinate dalla più alla meno cambiata

3. BERTopic

Notebook: analisi_bertopic_M5S.ipynb, analisi_bertopic_Lega.ipynb, analisi_bertopic_PD.ipynb. Individua i temi degli interventi e il loro andamento nel tempo. Gli outlier sono i segmenti non assegnati ad alcun tema.

I notebook di Lega e PD mantengono M5S in alcuni nomi di file, ma i risultati si riferiscono al rispettivo partito.

Risultati comuni a M5S, Lega e PD
segmenti_M5S.csv	Segmenti di testo analizzati, con i relativi metadati
documenti_con_topic_M5S_ridotti.csv	Tema assegnato a ogni segmento, prima e dopo la riduzione degli outlier
frasi_rappresentative_topic.csv	Testi rappresentativi di ciascun tema
topic_info_originale.csv	Elenco dei temi, con numerosità e parole chiave, prima della riduzione
topic_info_ridotto.csv	Elenco dei temi dopo la riduzione degli outlier
topic_per_periodo_M5S.csv	Parole chiave e frequenza di ogni tema nei tre governi
frequenze_topic_per_periodo.csv	Numero di segmenti per tema e governo
proporzioni_topic_per_periodo.csv	Peso relativo dei temi in ciascun governo
proporzioni_topic_temporali.csv	Peso dei temi per intervalli di tempo
confronto_quote_outlier_per_periodo.csv	Percentuale di outlier prima e dopo la riduzione
quota_outlier_temporale.csv	Andamento degli outlier nel tempo
parole_frequenti_outlier.csv	Parole e coppie di parole più frequenti negli outlier
campione_segmenti_outlier.csv	Campione di segmenti rimasti senza tema, per il controllo manuale

Risultati solo per M5S e PD

transizioni_topic_originali_ridotti.csv	Spostamento dei segmenti tra temi dopo la riduzione
confronto_topic_originali_ridotti.csv	Dimensione e parole chiave dei temi prima e dopo la riduzione

Risultati solo per M5S

conteggi_assoluti_macroaree_M5S_aggiornati.csv	Numero di segmenti per macroarea tematica e governo
frequenze_relative_macroaree_M5S_aggiornate.csv	Percentuale di segmenti per macroarea e governo
frequenze_relative_macroaree_M5S_formato_lungo.csv	Le stesse percentuali, con una riga per macroarea e governo
associazione_macroaree_topic.csv	Temi che compongono ciascuna macroarea
4. Sentiment ed emozioni

Notebook: sentiment_emotion_analysis_multicorpora.ipynb. Analizza il tono delle frasi su temi selezionati, per partito e governo.

File	Risultato

frasi_estratte_per_tema.csv	Frasi individuate per ciascun tema
riepilogo_ricerca_tematica.csv	Numero di frasi e interventi trovati per partito, tema e governo
controllo_termini_trovati.csv	Frasi trovate da ciascun termine di ricerca
classificazione_sentiment_emozioni_dettaglio.csv	Sentiment ed emozione assegnati a ogni frase
riepilogo_sentiment_emozioni_corpus_tema_periodo.csv	Percentuali di sentiment ed emozioni per partito, tema e governo
riepilogo_sentiment_emozioni_per_intervento.csv	Medie calcolate dando lo stesso peso a ogni intervento
campione_validazione_manuale.csv	Campione di frasi da annotare a mano per verificare il modello

