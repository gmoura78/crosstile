s=open('src.html').read()
sp='/tmp/claude-0/s/062992668561/scratchpad/'
s=s.replace('__WORDS__',open(sp+'words.txt').read()).replace('__EASY__',open(sp+'easy.txt').read())
open('index.html','w').write(s)
print(len(s))
