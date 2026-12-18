#!/usr/bin/env python3
"""Run: ValaQuenta/.venv/bin/python coverage_audit.py   (texts are fetched into the scratchpad, never into a repository)"""
import html, json, math, os, random, re, subprocess, sys, time, urllib.parse, urllib.request
from collections import Counter, defaultdict
from pathlib import Path
import numpy as np
from nltk.corpus import wordnet as wn, stopwords, brown, words as nwords
from nltk.corpus import lin_thesaurus as LIN
UA = os.environ.get('CLAUDE_UA') or 'Mozilla/5.0 (X11; Linux x86_64; rv:128.0) Gecko/20100101 Firefox/128.0'
CACHE = Path('/home/rendier/Projects/ThePlace/.claude/tmp/claude-1000/s/750806131757/scratchpad/audit_texts'); CACHE.mkdir(parents=True, exist_ok=True)
HERE = Path(__file__).resolve().parent; OUT = {}
STOP = set(stopwords.words('english'))
try:
    from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS; STOP |= set(ENGLISH_STOP_WORDS)
except Exception: pass
STOP |= set('would could should may might must shall can cannot whether although upon toward towards among amid per via etc since whose something anything everything nothing someone anyone everyone somebody anybody everybody without within whereas whilst unless until onto thus hence thereby therefore however moreover furthermore nevertheless otherwise perhaps maybe also still yet already always never often ever once twice else too very quite rather pp et al ch trans vol eds ed cf ibid viz ie eg'.split())
POS = ('n', 'v', 'a', 'r')
def has_wn(w):
    return any(wn.synsets(w, p) for p in POS) or bool(wn.morphy(w))
_cache = {}
def nsyn(w):
    if w not in _cache: _cache[w] = len({s for p in POS for s in wn.synsets(w, p)})
    return _cache[w]
# ---- C1 ----
inv = {}
for p in POS:
    ln = list(wn.all_lemma_names(p)); inv[p] = dict(lemmas=len(ln), synsets=len(list(wn.all_synsets(p))), multiword=sum(1 for x in ln if '_' in x or '-' in x))
OUT['C1_inventory'] = inv; alll = set(l for p in POS for l in wn.all_lemma_names(p)); OUT['C1_unique_lemma_strings'] = len(alll); OUT['C1_single_word'] = sum(1 for x in alll if '_' not in x and '-' not in x)
# ---- C2 ----
def wl_cov(ws):
    ws = [w for w in ws if w.isalpha()]; direct = sum(1 for w in ws if w.lower() in alll); anyp = sum(1 for w in ws if has_wn(w.lower()))
    cap = [w for w in ws if w[0].isupper()]; low = [w for w in ws if not w[0].isupper()]
    return dict(words=len(ws), found_directly=direct, found_with_morphy=anyp, capitalised=len(cap), capitalised_found=sum(1 for w in cap if has_wn(w.lower())), lowercase=len(low), lowercase_found=sum(1 for w in low if has_wn(w)))
OUT['C2_nltk_words_en'] = wl_cov(nwords.words('en'))
OUT['C2_system_american_english'] = wl_cov([l.strip() for l in open('/usr/share/dict/american-english', errors='ignore') if l.strip() and "'" not in l])
# ---- C3 text sources ----
def tokens(text):
    text = re.sub(r'\$[^$]*\$', ' ', text); text = re.sub(r'\\[A-Za-z]+', ' ', text)
    return [t.lower() for t in re.findall(r"[A-Za-z]{2,}", text)]
def fetch(url, name, sleep=0):
    f = CACHE / name
    if f.exists(): return f.read_text(errors='ignore')
    req = urllib.request.Request(url, headers={'User-Agent': UA}); t = urllib.request.urlopen(req, timeout=60).read().decode('utf8', 'ignore'); f.write_text(t); time.sleep(sleep); return t
def arxiv(cat, n=100):
    q = urllib.parse.urlencode({'search_query': f'cat:{cat}', 'start': 0, 'max_results': n, 'sortBy': 'submittedDate'})
    x = fetch('http://export.arxiv.org/api/query?' + q, f'arxiv_{cat}.xml', 4)
    return ' '.join(html.unescape(s) for s in re.findall(r'<summary>(.*?)</summary>', x, re.S))
texts = {}
texts['brown_test_files'] = ' '.join(' '.join(brown.words(f)) for i, f in enumerate(brown.fileids()) if i % 5 == 4)
sep = sorted((Path.home() / 'Documents/Collections/StanfordEncyclopedia/html').glob('*.html')); random.Random(1).shuffle(sep)
def strip_html(h): return html.unescape(re.sub(r'<[^>]+>', ' ', re.sub(r'<(script|style)[^>]*>.*?</\1>', ' ', h, flags=re.S)))
texts['sep_philosophy_150_pages'] = ' '.join(strip_html(p.read_text(errors='ignore')) for p in sep[:150])
for cat, name in (('physics.gen-ph', 'arxiv_physics'), ('math.NT', 'arxiv_mathematics'), ('q-bio.GN', 'arxiv_quantitative_biology'), ('cs.CL', 'arxiv_computer_science')):
    try: texts[name] = arxiv(cat)
    except Exception as e: OUT[f'C3_{name}_fetch_error'] = str(e)[:100]
try:
    url = 'https://www.gutenberg.org/cache/epub/2449/pg2449.txt'
    legal = fetch(url, 'gutenberg_2449.txt'); head = legal[:400].replace('\n', ' ')
    OUT['C3_legal_source'] = dict(url=url, title_line=head[:160], chars=len(legal))
    if 'common law' in head.lower(): texts['law_holmes_the_common_law_1881'] = legal
except Exception as e: OUT['C3_legal_fetch_error'] = str(e)[:120]
def pdf_text(paths, pages):
    out = []
    for p in paths:
        try: out.append(subprocess.run(['pdftotext', '-l', str(pages), str(p), '-'], capture_output=True, text=True, timeout=90).stdout)
        except Exception: pass
    return ' '.join(out)
D = Path.home() / 'Documents'
texts['chemistry_organic_folder_47_pdfs'] = pdf_text(sorted((D / 'Herbs-Medicine-Health/Organic').glob('*.pdf')), 60)
texts['patents_53_files_legal_technical_claims'] = pdf_text(sorted((D / 'Patents').rglob('*.pdf')), 40)
texts['clinical_medicine_DSM5_first_250_pages'] = pdf_text([D / 'Herbs-Medicine-Health/DSM-5.pdf'], 250)
texts['archaic_natural_history_pliny_first_80_pages'] = pdf_text([D / 'Herbs-Medicine-Health/herbs/plinysnaturalhis00plinrich.pdf'], 80)
texts['mathematics_physics_folder_6_files'] = pdf_text(sorted((D / 'Mathematics-Physics').glob('*.pdf')), 80)
pdfs = sorted((Path.home() / 'Documents/Herbs-Medicine-Health').rglob('*.pdf')); random.Random(2).shuffle(pdfs); med = []
for p in pdfs[:25]:
    try: med.append(subprocess.run(['pdftotext', '-l', '40', str(p), '-'], capture_output=True, text=True, timeout=60).stdout)
    except Exception: pass
texts['medicine_herbal_25_pdfs_first_40_pages'] = ' '.join(med)
cov = {}
for name, t in texts.items():
    tk = tokens(t)
    if len(tk) < 2000: cov[name] = dict(tokens=len(tk), note='too little text'); continue
    c = Counter(tk); content = [w for w in tk if w not in STOP]; cc = Counter(content)
    miss = Counter({w: n for w, n in cc.items() if not has_wn(w)})
    covered_tok = [w for w in content if has_wn(w)]
    cov[name] = dict(tokens=len(tk), types=len(c), content_tokens=len(content), content_types=len(cc),
                     content_token_coverage=round(sum(cc[w] for w in cc if w not in miss) / len(content), 4), content_type_coverage=round(1 - len(miss) / len(cc), 4),
                     missing_types_seen_once=sum(1 for w, n in miss.items() if n == 1), top_missing=[w for w, _ in miss.most_common(18)],
                     closed_class_tokens_share=round(1 - len(content) / len(tk), 3),
                     mean_senses_per_covered_token=round(float(np.mean([nsyn(w) for w in covered_tok])), 2), share_covered_tokens_with_10plus_senses=round(float(np.mean([nsyn(w) >= 10 for w in covered_tok])), 3),
                     share_covered_types_monosemous=round(float(np.mean([nsyn(w) == 1 for w in set(covered_tok)])), 3))
OUT['C3_text_coverage'] = cov
# ---- C4 ----
OUT['C4_senses'] = {w: {p: len(wn.synsets(w, p)) for p in POS if wn.synsets(w, p)} for w in ('run', 'set', 'take', 'go', 'get', 'make', 'play', 'turn', 'bank', 'cell', 'party')}
sw = [l for l in alll if '_' not in l and '-' not in l]; ns = np.array([nsyn(l) for l in sw]); OUT['C4_single_word_lemmas'] = dict(count=len(sw), monosemous_share=float(np.mean(ns == 1)), mean_senses=float(ns.mean()), max=int(ns.max()), share_with_5plus=float(np.mean(ns >= 5)), top=sorted(((nsyn(l), l) for l in sw), reverse=True)[:6])
# ---- C5 ----
rnd = random.Random(5)
def lin_top(w, k=5):
    try: r = LIN.scored_synonyms(w); sc = next(s for f, s in r if f == 'simN.lsp'); return [x for x, _ in sorted(sc, key=lambda z: -z[1])[:k]]
    except Exception: return []
def rel(a, b):
    sa, sb = wn.synsets(a, 'n'), wn.synsets(b, 'n')
    if not sa: return 'word_not_in_wordnet'
    if not sb: return 'neighbour_not_in_wordnet'
    if set(sa) & set(sb): return 'synonym'
    ha = {h for s in sa for h in s.hypernyms()}; hb = {h for s in sb for h in s.hypernyms()}
    if (set(sb) & ha) or (set(sa) & hb): return 'direct_hypernym_or_hyponym'
    if ha & hb: return 'sister'
    d = min((x.shortest_path_distance(y) or 99) for x in sa[:6] for y in sb[:6])
    return 'within_distance_3' if d <= 3 else 'unrelated'
nn = [l for l in sw if wn.synsets(l, 'n')]; rnd.shuffle(nn); sample = []
for w in nn:
    t = lin_top(w)
    if t: sample.append((w, t))
    if len(sample) >= 400: break
real, base = Counter(), Counter()
pool = [w for w, _ in sample]
for w, t in sample:
    for x in t: real[rel(w, x)] += 1; base[rel(w, rnd.choice(pool))] += 1
tot = sum(real.values()); btot = sum(base.values())
OUT['C5_lin_vs_wordnet_top5_of_400_nouns'] = dict(neighbours=tot, real={k: round(v / tot, 3) for k, v in real.most_common()}, random_pairs={k: round(v / btot, 3) for k, v in base.most_common()})
# ---- C6 ----
dat = open('/usr/share/mythes/th_en_US_v2.dat', encoding='utf8', errors='ignore').read().split('\n'); idx = {}; i = 1
while i < len(dat):
    m = re.match(r'^(.+)\|(\d+)$', dat[i])
    if not m: i += 1; continue
    n = int(m.group(2)); idx[m.group(1)] = [l.split('|') for l in dat[i + 1:i + 1 + n]]; i += n + 1
heads = [h for h in idx if h in alll and '_' not in h and ' ' not in h]; rnd.shuffle(heads); exact = reach = new_oov = tot_syn = lines = in_wn_not_reached = 0
PM = {'noun': 'n', 'verb': 'v', 'adj': 'a', 'adv': 'r'}
for h in heads[:400]:
    for ln in idx[h]:
        pos = PM.get(ln[0].strip('()').split()[0] if ln[0].startswith('(') else '', None)
        if not pos: continue
        syn = {s.replace(' ', '_').lower() for s in ln[1:] if s and '(' not in s}
        if not syn: continue
        lines += 1; ss = wn.synsets(h, pos); R = set()
        for s in ss:
            R |= {l.lower() for l in s.lemma_names()}
            for rr in (s.similar_tos() + s.also_sees() + s.hypernyms() + s.hyponyms() + s.attributes()): R |= {l.lower() for l in rr.lemma_names()}
            for l in s.lemmas():
                for a in l.antonyms(): R.add(a.name().lower())
        sets = [{l.lower() for l in s.lemma_names()} - {h} for s in ss]
        exact += int(any(syn == x for x in sets)); tot_syn += len(syn); reach += len(syn & R); new_oov += sum(1 for s in syn if s not in alll); in_wn_not_reached += sum(1 for s in syn if s in alll and s not in R)
OUT['C6_mythes_vs_wordnet'] = dict(headwords_sampled=min(400, len(heads)), sense_lines=lines, lines_identical_to_a_wordnet_synset=round(exact / lines, 3), synonyms=tot_syn, synonyms_reachable_in_wordnet_one_step=round(reach / tot_syn, 3), synonyms_not_a_wordnet_lemma=round(new_oov / tot_syn, 3), synonyms_in_wordnet_but_not_one_step=round(in_wn_not_reached / tot_syn, 3))
json.dump(OUT, open(HERE / 'coverage_audit.json', 'w'), indent=1, default=str); print('done')
