import re,html,sys
from paginas import *
norm=lambda s: re.sub(r"\W+","",html.unescape(re.sub(r"<[^>]+>","",s))).lower()
T=norm("".join(v[2] for v in PG.values())); Z=norm(FUNC)
def tex(x):
    if isinstance(x,str): yield x
    elif isinstance(x,(list,tuple)):
        for y in x: yield from tex(y)
    elif isinstance(x,dict):
        for y in x.values(): yield from tex(y)
n=p=z=0; F={}
for i,b in enumerate(B):
    if b[0] in("salto","toc","portada","img","foto"): continue
    for t in tex(b[1:]):
        if len(t)<40 or re.match(r"^[\w/.:-]+$",t): continue
        n+=1; k=norm(tx(t)) 
        if k in T: p+=1
        elif k in Z: z+=1
        else: F.setdefault((i,b[0]),[]).append(t[:90])
print(n,"textos · portal",p,"· solo zona",z,"· no llevados",sum(map(len,F.values())))
for k,v in F.items(): print(k,v[:2])
