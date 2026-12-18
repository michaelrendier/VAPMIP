# Coders and neighbourhoods: pre-registration (2026-12-17, written before any run)

Author's request: "i think the ANS can point around contextual neighborhoods...adjusting a word by context
to one that we have with context 'hashed' in...would you test all of these". The expected answer (ANS CAN
point around contextual neighbourhoods) is STATED by the author; it enters no computation.
Claude said beforehand (same conversation) that ANS states have no neighbourhoods. Both claims are under test.

Data: NLTK Brown, universal tags, WordNet 3.0. Every 5th file held out. Symbol = (word, tag).
ASSIGNED (chosen here, before results; none tuned afterwards): hold-out 1/5; vocabulary = train count >= 2;
pair words >= 50 train occurrences (also 20); contexts >= 5 occurrences in train AND held-out; escape rule
PPM method C, e = d/(n+d); sqrt (Hellinger) rows for similarity; 200 permutations; seed 20261217.

T1  semantic vs contextual. NOUN and VERB pairs. WordNet path distance (first sense; min over senses) against
    (a) similarity of successor distributions, (b) same-sentence association (PMI). MI and Spearman.
    Null: word identities permuted inside frequency deciles. IF INDEPENDENT: MI inside the null.
    Note: (a) is itself a substitutability measure; (b) is the co-occurrence one. Claude's table mixed these.
T2  rANS on the 19-vector of every synset: exact bits, round trip, fraction <= 64 and <= 256 bits.
    No hypothesis; a measurement.
T3  ANS as a pointer. State = rANS push of w1 then w2. Table order: alphabetical, random, WordNet
    lexicographer file, context (2nd singular vector of TRAIN neighbour counts). Closeness: |state rank
    difference|, |x mod M difference|. Against HELD-OUT successor similarity of the two contexts.
    IF FALSE: Spearman inside the permutation null. Also reported separately for pairs that do not share w2,
    because a shared last word is carried by the residue by construction (not a finding).
T4  Guide Path cost in bits per held-out word (arithmetic-code length = -log2 p): unigram; slot; previous;
    previous+slot; previous+slot with escape through neighbours of observed successors: WordNet sisters,
    context-order (ANS table) neighbours, context cosine neighbours, random neighbours. Each control uses the
    SAME neighbourhood size per word as WordNet's. IF NEIGHBOURS DO NOT HELP: not below the random control.
    The slot tag is the gold tag: INPUT (stands in for the constructor). Its cost H(tag|previous) is
    reported separately.
