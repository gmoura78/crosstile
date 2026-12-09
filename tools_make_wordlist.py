from wordfreq import top_n_list, zipf_frequency
from english_words import get_english_words_set as g
raw=g(['web2','gcide'],lower=False,alpha=True)
base={w for w in raw if w==w.lower()}
ban=set('hein fei jos foo selena ya'.split())
cand=[w for w in top_n_list('en',200000) if w.isalpha() and w.isascii() and 3<=len(w)<=9 and zipf_frequency(w,'en')>=2.6]
def ok(w):
    if w in base: return True
    for suf,rep in (('s',''),('es',''),('ies','y'),('ed',''),('d',''),('ing',''),('ing','e'),('er',''),('ers',''),('est',''),('ly',''),('ied','y')):
        if w.endswith(suf) and len(w)-len(suf)>=3:
            st=w[:-len(suf)]+rep
            if st in base: return True
            if len(st)>3 and st[-1]==st[-2] and st[:-1] in base: return True
    return False
words=sorted({w for w in cand if ok(w) and w not in ban})
two="aa ab ad ae ag ah ai al am an ar as at aw ax ay ba be bi bo by da de do ed ef eh el em en er es ex fa fe gi go ha he hi hm ho id if in is it jo ka ki la li lo ma me mi mm mo mu my na ne no nu od oe of oh oi om on op or os ow ox oy pa pe pi po qi re sh si so ta ti to uh um un up us ut we wo xi xu ya ye yo za".split()
words=sorted(set(words)|set(two))
print(len(words), sum(len(w)+1 for w in words))
# common set for easy AI: zipf>=4
easy=[w for w in words if zipf_frequency(w,'en')>=3.9]
print(len(easy))
open('data/words.txt','w').write(' '.join(words))
open('data/easy.txt','w').write(' '.join(easy))
for t in ['john','obama','the','cat','zzzz','movies','games','played']: print(t,t in words)
