import os
d=os.path.dirname(os.path.abspath(__file__))
s=open(d+'/src.html').read()
s=s.replace('__WORDS__',open(d+'/data/words.txt').read()).replace('__EASY__',open(d+'/data/easy.txt').read())
open(d+'/index.html','w').write(s)
print('built',len(s))
