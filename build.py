import os,json
d=os.path.dirname(os.path.abspath(__file__))
s=open(d+'/src.html').read()
v=open(d+'/data/vocab.txt',encoding='utf8').read()
import glob
ex={}
for f in glob.glob(d+'/data/banks/*.txt'):
    ex[os.path.basename(f)[:-4]]=';'.join(l.strip() for l in open(f,encoding='utf8') if '|' in l)
s=s.replace('__EXTRA__',json.dumps(ex,ensure_ascii=False))
s=s.replace('__VOCAB__',json.dumps(v,ensure_ascii=False))
open(d+'/index.html','w',encoding='utf8').write(s)
print('built',len(s))
