"""Builds data/vocab.txt (answer|short clue|optional long clue) from WordNet 3.0 + wordfreq.
Needs: pip download wn==0.0.23 (bundles WordNet data) extracted to WN, and `pip install wordfreq`."""
import re,sys
from wordfreq import zipf_frequency as zf
WN=sys.argv[1] if len(sys.argv)>1 else '/tmp/wnx/wn-0.0.23/wn/data/wordnet-3.0/'
POS={'noun':'n','verb':'v','adj':'a','adv':'r'}
syn={}  # (pos,offset)->(words,gloss)
for p in POS:
    for line in open(WN+'data.'+p,encoding='utf8'):
        if line.startswith('  '):continue
        head,_,gloss=line.partition('|')
        f=head.split();wc=int(f[3],16)
        ws=[re.sub(r'\(.*\)$','',f[4+2*i]) for i in range(wc)]
        idx=4+2*wc;pc=int(f[idx]);hyp=[f[idx+1+4*k+1] for k in range(pc) if f[idx+1+4*k]=='@']
        syn[(p,f[0])]=(ws,gloss.strip(),hyp[0] if hyp else None)
best={}  # lemma -> (tag,pos,offset)
senses={}  # (lemma,pos)->offsets
DICT=set(open('data/dict_words.txt').read().split())
BADSUB=('fuck','shit','tit','nipple','sexual','intercourse','whore','slut','penis','vagin','rape','porn','genital','nazi','cunt','dick','piss','bitch','erotic','sex','kill','murder','suicide','drug','cocaine','heroin','semen','urin','excrement','feces','fart','nigg','fag','retard')
GENERIC=set('action thing kind type item part make give take move state act thing stuff matter'.split())
BLOCK=set('ass damn rape slut whore fuck shit cunt dick cock piss tits nazi bitch fag dyke retard sexy porn nude anal anus penis vagina semen'.split())
for p in POS:
    for line in open(WN+'index.'+p,encoding='utf8'):
        if line.startswith('  '):continue
        t=line.split();lem=t[0];pc=int(t[3]);i=4+pc
        tag=int(t[i+1]);offs=t[i+2:]
        if not offs or not lem.isalpha() or not lem.islower():continue
        senses[(lem,p)]=offs
        cur=best.get(lem)
        if cur is None or tag>cur[0]:best[lem]=(tag,p,offs[0])
def bad(ans,w):
    a,w=ans.lower(),w.lower()
    return a in w or w in a or a[:4]==w[:4] or (len(w)>=4 and a[:3]==w[:3] and len(a)>4)
def clean_gloss(g):
    g=g.split(';')[0]
    g=re.sub(r'\([^)]*\)','',g).strip().strip('"').strip()
    return g
STOP=set('a an the of to and with in that for or by which who whose on at as from into is are be being it its'.split())
def shortgloss(s,n=24):
    if len(s)<=n:return s
    ws=s.split();out=''
    for w in ws:
        if len((out+' '+w).strip())>n:break
        out=(out+' '+w).strip()
    ws=out.split()
    while ws and ws[-1].lower().strip(',') in STOP:ws.pop()
    return ' '.join(ws).rstrip(',:;-')
def trunc(s,n):
    if len(s)<=n:return s
    s=s[:n].rsplit(' ',1)[0]
    return s.rstrip(',:;-')+'…'
out={};
for lem,(tag,p,off) in best.items():
    if not(3<=len(lem)<=7):continue
    z=zf(lem,'en')
    if z<3.4 or lem not in DICT or lem in BLOCK:continue
    ws,gloss,hyp=syn[(p,off)]
    cands=[w for w in ws if w!=lem and w.isalpha() and w.islower() and 3<=len(w)<=10 and not bad(lem,w) and zf(w,'en')>=3.3 and w not in GENERIC and off in senses.get((w,p),[])[:2] and w not in BLOCK]
    g=clean_gloss(gloss)
    gbad=any(bad(lem,x) for x in re.findall(r'[a-z]+',g.lower()) if len(x)>=4) or lem in re.findall(r'[a-z]+',g.lower())
    if cands:
        w=max(cands,key=lambda x:zf(x,'en'));short=w.capitalize()
        long=(w.capitalize()+('' if gbad else ' — '+trunc(g[0].upper()+g[1:],70)))
        out[lem]=(short,long if long!=short else '',p,w)
    elif g and not gbad and len(g)>=4:
        sg=g[0].upper()+g[1:]
        sg=sg if len(sg)<=40 else shortgloss(sg,32)
        if len(sg)>=7:out[lem]=(sg,trunc(g[0].upper()+g[1:],80),p,None)
# plurals of nouns with synonym clue
extra={}
for lem,(short,long,p,w) in out.items():
    if p=='noun' and w and zf(lem+'s','en')>=3.2 and not lem.endswith('s') and len(lem)<=6 and (lem+'s') not in out:
        pl=w+('es' if w.endswith(('s','x','z','ch','sh')) else 's') if not w.endswith('y') else w[:-1]+'ies'
        pa=lem+('es' if lem.endswith(('x','z','ch','sh')) else 's') if not lem.endswith('y') else lem[:-1]+'ies'
        if 3<=len(pa)<=7:extra[pa]=(pl.capitalize(),'','plural',None)
out.update({k:v for k,v in extra.items() if k not in out})
lines=[]
for a,(s,l,_,_) in sorted(out.items()):
    if '|' in s or ';' in s or '|' in l or ';' in l:continue
    if any(b in (a+' '+s+' '+l).lower() for b in BADSUB):continue
    lines.append(a+'|'+s+('|'+l if l else ''))
open('data/vocab.txt','w',encoding='utf8').write(';'.join(lines))
import collections
print(len(lines),sum(len(x)+1 for x in lines),collections.Counter(len(x.split('|')[0]) for x in lines))
