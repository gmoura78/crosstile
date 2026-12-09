import os,json
d=os.path.dirname(os.path.abspath(__file__))
s=open(d+'/src.html').read()
v=open(d+'/data/vocab.txt',encoding='utf8').read()
s=s.replace('__VOCAB__',json.dumps(v,ensure_ascii=False))
open(d+'/index.html','w',encoding='utf8').write(s)
print('built',len(s))
