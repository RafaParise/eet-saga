"""conferir_frases.py ARQUIVO.md...: cada frase entre aspas da entrega do Duet esta na pagina que ela cita? "mesmo link" = o da linha de cima. Achada prova a citacao, nao a conclusao (31/12/2026)"""
import json,re,html,sys,urllib.parse,urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
E=Path.home()/"Projetos/Enhanced Edition Trilogy (EET)/entrada-duet"; W=Path.home()/".cache/nucleo-medidas/r21/w"
def baixa(u):
    d=W/(re.sub(r"[^\w().-]+","_",u.split("//")[1])[:150]+".txt")
    if d.exists(): return u,d.read_text()
    q=u.split("#")[0]; m=re.match(r"https://([a-z0-9-]+\.fandom\.com)/wiki/([^?]+)",u)
    if m: q=f"https://{m[1]}/api.php?"+urllib.parse.urlencode(dict(action="parse",page=urllib.parse.unquote(m[2]),prop="text",format="json",redirects=1))
    try:
        b=urllib.request.urlopen(urllib.request.Request(q,headers={"User-Agent":"Mozilla/5.0 (wiki reader)"}),timeout=25).read().decode("utf-8","replace")
        if m: b=json.loads(b)["parse"]["text"]["*"]
        t=html.unescape(re.sub(r"<[^>]+>","",re.sub(r'(?s)<(style|script).*?</\1>','',b))); d.write_text(t); return u,t
    except Exception as e: return u,f"!ERRO {e!r}"[:80]
def liso(t):
    t=re.sub(r"\[\[(?:[^\]|]*\|)?([^\]]*)\]\]",r"\1",t.replace("\\|","|").replace('\\"','"')).replace("''","")
    return re.sub(r"[^a-z0-9]+","",html.unescape(t).lower())
def linhas(p):
    ult=None
    for i,l in enumerate(p.read_text().split("\n"),1):
        us=[u.rstrip(".,;)") for u in re.findall(r"https?://[^\s|<>\"]+",l)]
        if us: ult=us
        for f in re.findall(r'["“«]((?:\\"|[^"”»])+)["”»]',l):
            if len(liso(f))>=12 and ult: yield i,ult,f
for nome in sys.argv[1:]:
    p=E/nome if "/" not in nome else Path(nome); L=list(linhas(p)); us={u for _,q,_ in L for u in q}
    with ThreadPoolExecutor(6) as ex: pag=dict(ex.map(baixa,us))
    for u in sorted(us):
        if pag[u].startswith("!ERRO"): print("NAO ABRIU",u,pag[u])
    ok=fora=sem=0
    for i,q,f in L:
        ts=[liso(pag[u]) for u in q if not pag[u].startswith("!ERRO")]
        pedacos=[liso(x) for x in re.split(r"\.\.\.|…",f)]
        if not ts: sem+=1
        elif any(all(x in t for x in pedacos) for t in ts): ok+=1
        else: fora+=1; print(f"  linha {i}: FORA: {f[:130]}  <- {q[0][:80]}")
    print(f"{p.name}: {ok} frases achadas, {fora} fora, {sem} sem pagina, de {len(L)}")
