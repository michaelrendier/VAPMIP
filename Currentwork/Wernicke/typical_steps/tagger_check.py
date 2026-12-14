"""tagger_check.py: the registered sanity item: tag all corpora (cached in tagcache/), print the first sentences tagged and the class distribution per corpus, so a human can see whether the tagging is sensible."""
import collections, sys, time
sys.argv = [sys.argv[0]]
import typical_steps as T, constructors as K
corp = T.load_corpora()
out = []
for name, texts in corp.items():
    t0 = time.time(); tg = K.tag_corpus(name, texts)
    cnt = collections.Counter(c for tt in tg for s in tt for _, c in s); n = sum(cnt.values())
    out.append(f"## {name}: {len(texts)} texts, {sum(len(tt) for tt in tg)} sentences, {n} tokens ({time.time()-t0:.0f} s)")
    out.append("class shares: " + ", ".join(f"{c} {100*v/n:.1f}%" for c, v in cnt.most_common()))
    cont = sum(v for c, v in cnt.items() if c in K.CONTENT)
    out.append(f"content classes {100*cont/n:.1f}% of tokens, connecting classes {100*(n-cont)/n:.1f}%")
    for tt in tg[:2]:
        for s in tt[3:5]:
            out.append("   " + " ".join(f"{w}/{c}" for w, c in s[:24]))
    out.append("")
    print("\n".join(out[-9:]), flush=True)
open("tagger_check.txt", "w").write("\n".join(out))
