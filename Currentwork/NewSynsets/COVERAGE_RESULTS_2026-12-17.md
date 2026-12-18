# WordNet coverage, polysemy, and what the thesauri add: results (2026-12-17). Predictions: COVERAGE_PREREG.md. Numbers: coverage_audit.json. Script: coverage_audit.py.
WordNet 3.0 through NLTK; words matched by morphy, any part of speech; closed-class words removed with the NLTK and scikit-learn stop-word lists plus a hand list (WordNet leaves function words out by design); LaTeX stripped from the arXiv abstracts. A first run used only the NLTK list and counted would, could, whether, among as "missing": kept as the first draft, corrected here.

## C1 inventory
Nouns 117,798 lemmas / 82,115 synsets (62,411 multiword lemmas); verbs 11,529 / 13,767; adjectives 21,479 / 18,156; adverbs 4,481 / 3,621. 147,306 unique lemma strings, 77,898 of them single words.

## C2 word lists
The NLTK words list (235,884 alphabetic entries): 59,048 are WordNet lemmas directly, 61,811 with morphy (26%); lowercase 26%, capitalised 29%. The system american-english list (74,744 entries without apostrophes): 66,777 found (89%); lowercase 94%, capitalised 60%. The size of the "gap" is a property of the reference list: the 236k list is mostly rare forms and variants.

## C3 running text (content words; WordNet entry by morphy)
| source | content tokens covered | content types covered | mean senses per covered token | tokens with 10+ senses |
|---|---|---|---|---|
| Brown test files (general) | 95.5% | 92.3% | 8.4 | 30.6% |
| SEP, 150 pages (philosophy) | 88.9% | 54.4% | 7.1 | 23.1% |
| arXiv physics / mathematics / quantitative biology / computer science (100 abstracts each) | 90.9 / 89.2 / 90.8 / 93.4% | 86.2 / 81.2 / 88.4 / 89.4% | 7.4 / 8.3 / 7.4 / 8.1 | 25 / 29 / 25 / 29% |
| law: Holmes, The Common Law (1881, Gutenberg 2449) | 91.8% | 77.7% | 8.8 | 32.3% |
| chemistry: the 47 PDFs of `Organic/` (many Spanish and German, which inflate the gap) | 79.3% | 56.6% | 7.5 | 27.0% |
| clinical medicine: DSM-5, first 250 pages | 91.5% | 75.2% | 5.9 | 15.9% |
| herbal medicine, 25 PDFs | 93.7% | 86.6% | 7.2 | 23.9% |
| archaic natural history (Pliny, 80 pages) | 89.8% | 83.6% | 8.3 | 29.2% |
| the six files of `Mathematics-Physics` | 85.9% | 79.1% | 7.6 | 24.9% |
The patents folder yielded no text (the PDFs are images, which would need OCR).
What is missing is not common words: proper names and abbreviations; terms of art (assumpsit, privity, abelian, diophantine, modulo, cannabinoid, comorbidity, neurocognitive); recent coinages (tokenizer, GPU, dataset); spelling and derivational variants of entries that exist (spacetime for space-time, genomic for genomics); archaic forms (hath, doth, unto, whereof); foreign words and OCR noise. Most missing types occur once (SEP: 10,740 of the missing types).

## C4 polysemy
Senses (noun / verb): run 16 / 41; set 13 / 25 (and 7 adjective); take 2 / 42; go 4 / 30; get 1 / 36; make 2 / 49; play 17 / 35; turn 12 / 26. Over single-word lemmas: 65.3% have one sense, the mean is 1.97, 7.4% have five or more, the maximum is 75 (break). Over running tokens the picture reverses: 7 to 9 senses on average, and only 13 to 33% of the word types in the text are monosemous. Domain text is no less polysemous than general text (DSM-5 is the one lower value, 5.9); the terms of art are monosemous, but they are missing from WordNet, and the sentences around them use the same polysemous common words.

## C5 Lin's thesaurus against WordNet (top 5 neighbours of 400 nouns, 1,999 pairs)
Synonym 5.6%, direct hypernym or hyponym 6.0%, sister 7.9%, within path distance 3 7.9% (27.4% related in all); unrelated 46.4%; the neighbour is not in WordNet 26.3%. Random pairs: 98.5% unrelated, 1.5% related. Lin's neighbours are an associative, topical neighbourhood, not a source of synonyms; a quarter of them are words WordNet lacks.

## C6 MyThes against WordNet (400 headwords, 442 sense lines)
75.1% of lines are identical to a WordNet synset's lemma set; 95.9% of the synonyms are reachable in one step from the word's synsets; 0.1% are not WordNet lemmas. MyThes is WordNet re-expressed and adds nothing.
