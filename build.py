import os
d=os.path.dirname(os.path.abspath(__file__))
s=open(d+'/src.html').read()
open(d+'/index.html','w').write(s)
print('built',len(s))
