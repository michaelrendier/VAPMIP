# Freely available datasets and collections for the three Prime Directives

Searched 2026-11-29 (web search incl. GitHub, Hugging Face, Zenodo, project sites). **Licences are what the search results and project pages said that day; check each one before you download or share. Nothing below has been downloaded.** A line marked UNVERIFIED was not confirmed.

## Prime Directive I: Foundations (dissertation; the mathematics must be correct)
| source | what | licence (as found) | where |
|---|---|---|---|
| OpenWebMath | 14.7 B tokens of mathematical web text | ODC-By | huggingface.co/datasets/open-web-math/open-web-math ; arXiv 2310.06786 |
| Proof-Pile-2 (EleutherAI) | 55 B tokens of maths and science: arXiv, OpenWebMath, AlgebraicStack | see parts (arXiv via RedPajama) | huggingface.co/datasets/EleutherAI/proof-pile-2 |
| Proof-Pile (original) | 13 GB, 8.3 B tokens: arXiv, Stack Exchange, ProofWiki, Wikipedia, open books | mirror says Apache-2.0; UNVERIFIED upstream | huggingface.co/datasets/hoskinson-center/proof-pile |
| MathPile | about 9.5 B tokens of mathematics | UNVERIFIED | (search result only) |
| unarXive 2022 | 1.9 M arXiv papers with structured full text and citation network | the "full" Zenodo version includes non-permissively licensed papers; an open subset exists: CHECK | zenodo.org/record/7752754 ; arXiv 2303.14957 |
| peS2o | about 40 M open-access academic papers, cleaned (from S2ORC) | ODC-By | huggingface.co/datasets/allenai/peS2o |
| The Common Pile v0.1 | 8 TB public-domain and openly licensed text from 30 sources, incl. books, papers, StackExchange | open licences (Open Definition 2.1) | arXiv 2506.05209 ; Hugging Face and GitHub (EleutherAI) |
| ETD (theses and dissertations) full-text corpus | NOT FOUND in the search: the dissertation register needs its own search (NDLTD, university repositories) | | |

## Prime Directive II: Meaning (narrative and philosophy; need not be correct)
| source | what | licence (as found) | where |
|---|---|---|---|
| **Stanford Encyclopedia of Philosophy** | 1,873 entries (+ supplements) | authors keep copyright; the Terms of Use let an individual download and copy each entry; robots.txt: crawl-delay 5, archives and /css /js /font disallowed. **NOT in the .ptorrent (Cody, 2026-11-29): personal reading copy only, in `~/Documents/Plato.Stanford.Edu/`; never seeded or shared** | plato.stanford.edu |
| Project Gutenberg: PG-19 (DeepMind) | books published before 1919 | public domain in the US; check per work | github.com/deepmind/pg19 |
| Standardized Project Gutenberg Corpus | 59,503 books pre-processed, with metadata | check the Copyright Status field | github.com/pgcorpus/gutenberg ; zenodo.org/record/2422561 |
| Gutenberg Dammit | every plain-text Gutenberg file to 2016, with metadata | as above | github.com/aparrish/gutenberg-dammit |
| Standard Ebooks | curated public-domain editions, one GitHub repo per book; bulk downloads on the site | the edition is dedicated CC0; the texts are US public domain; check each repo's LICENSE | standardebooks.org ; github.com/standardebooks |
| Perseus canonical-greekLit (Plato, Aristotle and more, TEI XML) | Greek texts | CC BY-SA 4.0 (per-component copyright varies) | github.com/PerseusDL/canonical-greekLit |
| Open Greek and Latin / First1KGreek | more Greek and Latin | NOT confirmed by the search | (check the project) |
| The Common Pile v0.1 | includes about 300,000 public-domain books (Library of Congress, Internet Archive) | open licences | arXiv 2506.05209 |
| Wikisource | transcribed public-domain texts | CC BY-SA | wikisource.org |
Absurdity (the meeting point): seed the Wikipedia and Stanford Encyclopedia entries on absurdism and the absurd (see `PRIME_DIRECTIVES_FOR_THE_NEXT_MONAD.md`).

## Prime Directive III: Ptolemy's War Corpus (victims' responses and survivors' testimonies first)
| source | what | licence (as found) | where |
|---|---|---|---|
| CORHOH: Text Corpus of Holocaust Oral Histories | 500 oral-history transcripts (USHMM data), TEI | **CC BY-NC-SA 4.0** | data.mendeley.com/datasets/gz7v268252 |
| USHMM transcripts corpus (Dermentzi) | 1,873 USHMM oral-history transcripts, notebook on GitHub | check the repository; entries with restrictions were removed | (search result: GitHub notebook) |
| Let Them Speak (Yale Fortunoff, USC Shoah Foundation, USHMM) | about 2,700 English Holocaust testimonies with transcripts as a corpus | check the site's terms | lts.fortunoff.library.yale.edu |
| USC Shoah Foundation Visual History Archive | video testimonies including Rwanda | access restricted: video, not a text corpus | |
| Truth commissions: South Africa TRC, others | reports with thousands of victim statements | public reports; the TRC site did not answer when tested | justice.gov.za/trc ; usip.org truth commission digital collection |
| Slave narratives: DocSouth; Library of Congress Federal Writers' Project | first-person accounts | DocSouth answered; the LoC refuses plain requests (403) | docsouth.unc.edu/neh |
| Nuremberg trial documents (Avalon Project) | tribunal record incl. witness testimony | answered | avalon.law.yale.edu |
| USHMM Holocaust Encyclopedia; Yad Vashem; Armenian National Institute; Genocide Archive of Rwanda; DC-Cam (Cambodia); Hiroshima and Nagasaki museums | survivor material | each site's terms | all answered when tested |
| Wikipedia lists of wars, battles, genocides, massacres, famines, camps, war crimes (about 8,400 event titles harvested) | event articles as plain text | CC BY-SA | en.wikipedia.org (via the API, 5 s between requests) |
| UCDP Georeferenced Event Dataset | event data for armed conflict (numbers, not text) | free, citation required; licence name not found | ucdp.uu.se/downloads |
| Correlates of War | war data (numbers) | terms unclear: read correlatesofwar.org terms | correlatesofwar.org/data-sets |
Excluded on purpose: manuals for making weapons.
