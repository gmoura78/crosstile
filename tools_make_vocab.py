"""Builds data/vocab.txt from WordNet 3.0 + wordfreq + emoji.
Rows: `answer|variant~variant` (default clues) and `answer@theme|variant~variant` (theme-specific clues).
A variant is plain text, or `E:<emoji>` for a picture clue. Fill-in clues use ___.
Setup: pip install wordfreq emoji ; pip download wn==0.0.23 --no-deps (WordNet data bundled), extract, pass the wordnet-3.0 dir as argv[1]."""
import re,sys,collections
from wordfreq import zipf_frequency as zf
import emoji as EM
WN=sys.argv[1] if len(sys.argv)>1 else '/tmp/wnx/wn-0.0.23/wn/data/wordnet-3.0/'
POS={'noun':'n','verb':'v','adj':'a','adv':'r'}
DICT=set(open('data/dict_words.txt').read().split())
BADSUB=('fuck','shit','tit','nipple','sexual','intercourse','whore','slut','penis','vagin','rape','porn','genital','nazi','cunt','dick','piss','bitch','erotic','sex','kill','murder','suicide','drug','cocaine','heroin','semen','urin','excrement','feces','fart','nigg','fag','retard','corpse','death','dead ','die ','hell','damn','ass ','arse','booze','drunk','alcohol','gun','weapon')
BLOCK=set('ass damn rape slut whore fuck shit cunt dick cock piss tits nazi bitch fag dyke retard sexy porn nude anal anus penis vagina semen'.split())
GENERIC=set('action thing kind type item part make give take move state act stuff matter'.split())
WEAK=set('men ani goa sic alt gen wen oft neo cad fab anti hobby faculty ban trial display wally cole seth henry arse nut hacker default analogy loot swat hitch compile engage taken easing proudly unnamed needed shy coarse trunk venue ebony sneak bald boner pop earn donor tram sin edgy'.split())
STOP=set('a an the of to and with in that for or by which who whose on at as from into is are be being it its'.split())
NAT=r'^(United States|American|British|English|French|German|Italian|Spanish|Russian|Scottish|Irish|Welsh|Dutch|Greek|Roman|Chinese|Japanese|Canadian|Australian|Austrian|Swiss|Swedish|Danish|Norwegian|Polish|Indian|Egyptian|Hebrew|Jewish|Mexican|Brazilian|Argentine|Persian|Turkish|Arab|Israeli|Hungarian|Czech|Belgian|Portuguese|Finnish|Flemish|Algerian)\b'
CLAUSE=re.compile(r',| that | which | who | whose | especially | used | often | usually | typically | in which ')
def bad(ans,w):
    a,w=ans.lower(),w.lower()
    return a in w or w in a or a[:4]==w[:4] or (len(w)>=4 and a[:3]==w[:3] and len(a)>4)
def okc(t): return t and not any(b in t.lower() for b in BADSUB) and not any(c in t for c in '|;~@')
# ---- parse WordNet
syn={}
for p in POS:
    for line in open(WN+'data.'+p,encoding='utf8'):
        if line.startswith('  '):continue
        head,_,gloss=line.partition('|');f=head.split();wc=int(f[3],16)
        ws=[re.sub(r'\(.*\)$','',f[4+2*i]) for i in range(wc)]
        i=4+2*wc;pc=int(f[i]);ptr=[(f[i+1+4*k],f[i+2+4*k],f[i+3+4*k],f[i+4+4*k]) for k in range(pc)]
        syn[(POS[p],f[0])]=(ws,gloss.strip(),ptr)
index={};multi=collections.defaultdict(list)
for p in POS:
    for line in open(WN+'index.'+p,encoding='utf8'):
        if line.startswith('  '):continue
        t=line.split();lem=t[0];pc=int(t[3]);i=4+pc;tag=int(t[i+1]);offs=t[i+2:]
        if '_' in lem:
            ps=lem.split('_')
            if len(ps)==2 and all(x.isalpha() and x.islower() for x in ps):multi[lem].append(ps)
            continue
        if not lem.isalpha() or not lem.islower():continue
        index.setdefault(lem,{})[POS[p]]=(tag,offs)
def pn(c):return 'a' if c=='s' else c
# ---- theme closures
ROOTS={
 'food':'chef cook food beverage dish fruit vegetable meat dessert condiment pasta bread cheese spice herb nut drink sauce cereal seafood',
 'sports':'baseball_player basketball_player golfer tennis_player boxer runner swimmer skier footballer soccer_player sport athlete athletic_game ball_game racket_game court_game team_sport track_and_field gymnastics wrestling swimming',
 'music':'composer conductor pianist guitarist songwriter rock_group musician music musical_instrument musician singer musical_composition musical_notation song genre_of_music',
 'places':'city country geographical_area geological_formation body_of_water land continent island mountain river sea lake',
 'science':'physicist chemist biologist mathematician astronomer naturalist inventor astronaut chemical_element molecule subatomic_particle planet mineral gas bacteria virus',
 'history':'president general explorer revolutionary emperor philosopher pharaoh ruler monarch warrior fortification weapon armor war battle empire dynasty army soldier',
 'movies':'movie actor actress film_director comedian filmmaker theater show','tv':'television_host newscaster comedian television television_program broadcast network',
}
KEY={
 'movies':'film movie cinema actor actress theater theatre hollywood screenplay filmmaker',
 'tv':'television tv broadcast sitcom channel episode network telecast',
 'sports':'athlete athletic tournament league olympic baseball football basketball tennis golf soccer hockey rugby cricket boxing referee',
 'places':'city country capital river mountain island ocean continent nation desert valley coast peninsula village harbor jungle',
 'history':'ancient medieval dynasty empire emperor king queen monarch battle crusade knight castle pharaoh viking colony treaty feudal',
 'music':'music song singer instrument melody rhythm chord orchestra band opera guitar piano violin drum concert lyric tune harmony symphony jazz vocal',
 'science':'scientist chemical element atom molecule physics biology chemistry gene laboratory experiment planet astronomy bacteria virus mineral particle',
 'food':'food edible fruit vegetable dish cook bake meal beverage meat sauce cheese bread dessert flavor spice recipe cuisine ingredient',
}
KEYRE={t:re.compile(r'\b('+'|'.join(v.split())+r')s?\b',re.I) for t,v in KEY.items()}
closure={}
for th,rs in ROOTS.items():
    seen=set();stack=[]
    for r in rs.split():
        for off in (index.get(r,{}).get('n',(0,[]))[1][:2]):stack.append(('n',off))
    while stack:
        k=stack.pop()
        if k in seen:continue
        seen.add(k)
        for sym,off,pos,_ in syn[k][2]:
            if sym in('~','~i'):stack.append(('n',off))
    closure[th]=seen
def themes_of(k,gloss):
    out=[t for t,c in closure.items() if k in c]
    for t,rx in KEYRE.items():
        if t in('movies','tv','music','science'):continue
        if t not in out and rx.search(gloss.split(';')[0]):out.append(t)
    return out
# ---- clue builders
def tidy(g):
    g=re.sub(r'^(To|A|An|The) ','',g.strip());return g[:1].upper()+g[1:]
def gloss_clue(g0,lem):
    g0=re.sub(r'\([^)]*\)','',g0.split(';')[0]).strip().strip('"').strip()
    if len(g0)<4 or re.match(NAT,g0):return None
    words=re.findall(r'[a-z]+',g0.lower())
    if lem in words or any(bad(lem,x) for x in words if len(x)>=4):return None
    g=tidy(g0)
    if len(g)<=36:return g
    m=CLAUSE.search(g,10)
    if m and 10<=m.start()<=36:
        ws=g[:m.start()].strip().rstrip(',;:').split()
        while ws and ws[-1].lower() in STOP:ws.pop()
        c=' '.join(ws)
        if len(c)>=8 and not ws[-1].lower().endswith(('ed','ing','ly')):return c
    return None
def descendants(k,depth=3):
    out=[];front=[k];seen={k}
    for _ in range(depth):
        nxt=[]
        for x in front:
            for sym,off,pos,_ in syn[x][2]:
                if sym in('~','~i') and ('n',off) not in seen:
                    seen.add(('n',off));nxt.append(('n',off))
                    for w in syn[('n',off)][0]:
                        if w.isalpha() and w.islower():out.append(w)
        front=nxt
    return out
def variants(lem,pos,off,fills):
    k=(pos,off);ws,gloss,ptr=syn[k];v=[]
    # antonym
    for sym,o2,p2,st in ptr:
        if sym=='!' and st!='0000':
            s=int(st[:2],16);t=int(st[2:],16)
            if s>=1 and ws[s-1].split('(')[0]==lem:
                aw=re.sub(r'\(.*\)$','',syn[(pn(p2),o2)][0][t-1])
                if aw.isalpha() and aw.islower() and zf(aw,'en')>=4.0 and not bad(lem,aw) and aw not in BLOCK:v.append(('anto','Opposite of '+aw))
    # group (disabled: examples were too arbitrary)
    if False:
        ds=[w for w in set(descendants(k)) if zf(w,'en')>=4.4 and not bad(lem,w) and 3<=len(w)<=9 and w not in BLOCK]
        if len(ds)>=3:
            ds.sort(key=lambda x:-zf(x,'en'));a,b,c=ds[:3];v.append(('group',a.capitalize()+', '+b+' or '+c))
    # synonym
    cands=[w for w in ws if w!=lem and w.isalpha() and w.islower() and 3<=len(w)<=10 and not bad(lem,w) and zf(w,'en')>=3.3 and w not in GENERIC and w not in BLOCK and off in index.get(w,{}).get(pos,(0,[]))[1][:2]]
    if cands:v.append(('syn',max(cands,key=lambda x:zf(x,'en')).capitalize()))
    g=gloss_clue(gloss,lem)
    if g:v.append(('gloss',g))
    for f in fills:v.append(('fill',f))
    return [(t,c) for t,c in v if okc(c)]
fills={}
for lem,parts in multi.items():
    a,b=parts[0]
    if zf(a,'en')<3.6 or zf(b,'en')<3.6:continue
    pf=zf(a+' '+b,'en')
    if pf<2.0:continue
    fills.setdefault(a,[]).append((pf,'___ '+b.capitalize() if False else '___ '+b))
    fills.setdefault(b,[]).append((pf,a.capitalize()+' ___'))
def pickfills(a):
    l=sorted(set(fills.get(a,[])),reverse=True)[:2];return [t for _,t in l]
# emoji picture clues
names={}
FLAG=set()
for e,d in EM.EMOJI_DATA.items():
    if d.get('status',0)<=2 and d['E']<=13:
        n=d['en'].strip(':').lower().replace('_',' ')
        if re.fullmatch(r'[a-z]{3,9}',n):
            names.setdefault(n,e)
            if len(e)==2 and 0x1F1E6<=ord(e[0])<=0x1F1FF:FLAG.add(n)
def build():
    rows={}
    for lem,pp in index.items():
        if not(3<=len(lem)<=9):continue
        z=zf(lem,'en')
        if z<(4.0 if len(lem)==3 else 3.3) or lem not in DICT or lem in BLOCK or lem in WEAK:continue
        if lem.endswith('s') and not lem.endswith(('ss','us','is')) and (lem[:-1] in index or lem[:-2] in index):continue
        inflected=(lem.endswith('ed') and (lem[:-2] in index or lem[:-1] in index)) or (lem.endswith('ing') and (lem[:-3] in index or lem[:-3]+'e' in index))
        # primary sense = highest tag
        pos,(tag,offs)=max(pp.items(),key=lambda kv:kv[1][0])
        fl=pickfills(lem)
        vs=[] if inflected else variants(lem,pos,offs[0],fl)
        if inflected:vs=[x for x in variants(lem,pos,offs[0],fl) if x[0]!='gloss']
        if lem in names and lem not in FLAG:vs.append(('emoji','E:'+names[lem]))
        # diversity ordering: emoji, fill, anto, group, syn, gloss
        order={'emoji':0,'fill':1,'anto':2,'group':3,'syn':4,'gloss':5}
        vs.sort(key=lambda x:order[x[0]]);seen=set();out=[]
        for t,c in vs:
            if c in seen:continue
            seen.add(c);out.append(c)
        if out:rows[lem]=out[:4]
        # theme-specific senses
        for p2,(tg2,offs2) in pp.items():
            for off2 in offs2[:3]:
                k=(p2,off2)
                if p2!='n' and not KEYRE:continue
                ths=[t for t in themes_of(k,syn[k][1]) if p2=='n']
                if not ths:continue
                tv=variants(lem,p2,off2,[])
                tv=[c for t,c in sorted(tv,key=lambda x:order[x[0]])]
                if not tv:continue
                for th in ths:
                    key=lem+'@'+th
                    if key not in rows:rows[key]=tv[:3]
    # flags -> places
    for n in FLAG:
        if 3<=len(n)<=9:rows[n+'@places']=['E:'+names[n]]
    return rows

def proper_rows(rows):
    n=0
    for th,keys in closure.items():
        for k in keys:
            ws,gloss,ptr=syn[k]
            g=re.sub(r'\([^)]*\)','',gloss.split(';')[0]).strip().strip('"').strip()
            g=re.sub(r'\s+',' ',g)
            if len(g)<6:continue
            for w in ws:
                lem=w.lower()
                if not (3<=len(lem)<=9 and lem.isalpha()) or lem in BLOCK:continue
                key=lem+'@'+th
                if key in rows:continue
                if zf(lem,'en')<1.8 and not (w[0].isupper() and zf(lem,'en')>=1.0):continue
                if any(bad(lem,x) for x in re.findall(r'[a-z]+',g.lower()) if len(x)>=4):continue
                c=tidy(g).replace('~',' ').replace(';',',')
                if len(c)>38:
                    m=CLAUSE.search(c,10)
                    if not m or m.start()>38:continue
                    c=c[:m.start()].strip().rstrip(',;:')
                if len(c)<6:continue
                rows[key]=[c];n+=1
    print('proper',n)
rows=build()
proper_rows(rows)
def weakclue(lem):
    pp=index[lem];pos,(tag,offs)=max(pp.items(),key=lambda kv:kv[1][0])
    for off in offs[:3]:
        g=syn[(pos,off)][1].split(';')[0]
        g=re.sub(r'\([^)]*\)','',g).strip().strip('"').strip()
        if len(g)<5 or re.match(NAT,g) or re.match(r'(used|of |or |relating|characteri|having|a quantif|being|especially|any |one who|someone)',g.lower()):continue
        ws=re.findall(r'[a-z]+',g.lower())
        if lem in ws or any(bad(lem,x) for x in ws if len(x)>=4):continue
        g=tidy(g)
        if len(g)>34:
            m=CLAUSE.search(g,12)
            if not m or m.start()>34:continue
            g=g[:m.start()].strip().rstrip(',;:')
        if len(g)>=6:return g
    return None
nw=0
for lem,pp in index.items():
    if lem in rows or not(4<=len(lem)<=9) or lem not in DICT or lem in BLOCK or lem in WEAK:continue
    if zf(lem,'en')<2.4:continue
    if lem.endswith(('s','ed','ing','ly','er','est')) and (lem[:-1] in index or lem[:-2] in index or lem[:-3] in index):continue
    c=weakclue(lem)
    if c:rows['*'+lem]=[c];nw+=1
print('weak',nw)
def tier(k):
    w=k.lstrip('*').split('@')[0]
    if k.startswith('*'):return 2
    z=zf(w,'en');return 0 if z>=4.5 else 1 if z>=3.8 else 2
lines=[('*' if a.startswith('*') else '')+str(tier(a))+(a.lstrip('*'))+'|'+'~'.join(v) for a,v in sorted(rows.items())]
open('data/vocab.txt','w',encoding='utf8').write(';'.join(lines))
cnt=collections.Counter(k.split('@')[1] if '@' in k else 'default' for k in rows)
print(len(lines),sum(len(x)+1 for x in lines),dict(cnt))
