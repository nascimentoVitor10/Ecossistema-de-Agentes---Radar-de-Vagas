"""Adiciona transição (fade) e animações de entrada (fade) aos slides gerados.
Objetos com nome "aN-..." entram no clique N (o grupo 1 entra sozinho depois da transição);
"aNc-..." entra logo depois do grupo anterior, sem clique."""
import re, sys, zipfile, shutil

ENTRADA, SAIDA = sys.argv[1], sys.argv[2]
NOME = re.compile(r'^a(\d+)(c?)-')

def efeito(ids, spid, tipo, atraso=0):
    a, b, c = ids(), ids(), ids()
    return (f'<p:par><p:cTn id="{a}" presetID="10" presetClass="entr" presetSubtype="0" fill="hold" grpId="0" nodeType="{tipo}">'
            f'<p:stCondLst><p:cond delay="{atraso}"/></p:stCondLst><p:childTnLst>'
            f'<p:set><p:cBhvr><p:cTn id="{b}" dur="1" fill="hold"><p:stCondLst><p:cond delay="0"/></p:stCondLst></p:cTn>'
            f'<p:tgtEl><p:spTgt spid="{spid}"/></p:tgtEl><p:attrNameLst><p:attrName>style.visibility</p:attrName></p:attrNameLst></p:cBhvr>'
            f'<p:to><p:strVal val="visible"/></p:to></p:set>'
            f'<p:animEffect transition="in" filter="fade"><p:cBhvr><p:cTn id="{c}" dur="500"/>'
            f'<p:tgtEl><p:spTgt spid="{spid}"/></p:tgtEl></p:cBhvr></p:animEffect></p:childTnLst></p:cTn></p:par>')

def timing(xml):
    # (spid, grupo, encadeado, tipo do elemento, tem texto)
    objs = []
    for m in re.finditer(r'<p:(sp|graphicFrame)>(.*?)</p:\1>', xml, re.S):
        tag, corpo = m.groups()
        cnv = re.search(r'<p:cNvPr id="(\d+)" name="([^"]*)"', corpo)
        if not cnv: continue
        n = NOME.match(cnv.group(2))
        if not n: continue
        grafico = 'c:chart' in corpo
        objs.append((cnv.group(1), int(n.group(1)), bool(n.group(2)), tag, '<p:txBody>' in corpo, grafico))
    if not objs: return None
    contador = iter(range(3, 10000)); ids = lambda: next(contador)
    grupos = sorted({g for _, g, *_ in objs})
    passos = []  # cada passo de clique: lista de (grupo, encadeado)
    for g in grupos:
        enc = any(e for _, gg, e, *_ in objs if gg == g)
        if passos and enc: passos[-1].append(g)
        else: passos.append([g])
    cliques = []
    for i, passo in enumerate(passos):
        externo, interno = ids(), []
        atraso = 0
        for j, g in enumerate(passo):
            membros = [o for o in objs if o[1] == g]
            par_id = ids()
            efs = []
            for k, o in enumerate(membros):
                if k == 0:
                    tipo = ('afterEffect' if (i == 0 or j > 0) else 'clickEffect')
                else:
                    tipo = 'withEffect'
                efs.append(efeito(ids, o[0], tipo))
            interno.append(f'<p:par><p:cTn id="{par_id}" fill="hold"><p:stCondLst><p:cond delay="{atraso}"/></p:stCondLst>'
                           f'<p:childTnLst>{"".join(efs)}</p:childTnLst></p:cTn></p:par>')
            atraso += 500
        cond = '<p:cond delay="indefinite"/>' + ('<p:cond evt="onBegin" delay="0"><p:tn val="2"/></p:cond>' if i == 0 else '')
        cliques.append(f'<p:par><p:cTn id="{externo}" fill="hold"><p:stCondLst>{cond}</p:stCondLst>'
                       f'<p:childTnLst>{"".join(interno)}</p:childTnLst></p:cTn></p:par>')
    bld = []
    for spid, _, _, tag, texto, grafico in objs:
        if tag == 'sp' and texto: bld.append(f'<p:bldP spid="{spid}" grpId="0" animBg="1"/>')
        elif grafico: bld.append(f'<p:bldGraphic spid="{spid}" grpId="0"><p:bldAsOne/></p:bldGraphic>')
    return ('<p:timing><p:tnLst><p:par><p:cTn id="1" dur="indefinite" restart="never" nodeType="tmRoot"><p:childTnLst>'
            '<p:seq concurrent="1" nextAc="seek"><p:cTn id="2" dur="indefinite" nodeType="mainSeq"><p:childTnLst>'
            + ''.join(cliques) +
            '</p:childTnLst></p:cTn><p:prevCondLst><p:cond evt="onPrev" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:prevCondLst>'
            '<p:nextCondLst><p:cond evt="onNext" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:nextCondLst></p:seq>'
            '</p:childTnLst></p:cTn></p:par></p:tnLst>' + (f'<p:bldLst>{"".join(bld)}</p:bldLst>' if bld else '') + '</p:timing>')

TRANSICAO = '<p:transition spd="med"><p:fade/></p:transition>'
zin = zipfile.ZipFile(ENTRADA)
with zipfile.ZipFile(SAIDA, 'w', zipfile.ZIP_DEFLATED) as zout:
    for item in zin.infolist():
        dados = zin.read(item.filename)
        if re.fullmatch(r'ppt/slides/slide\d+\.xml', item.filename):
            xml = dados.decode('utf-8')
            assert '<p:timing' not in xml and '<p:transition' not in xml
            t = timing(xml) or ''
            fim = xml.index('</p:clrMapOvr>') + len('</p:clrMapOvr>') if '</p:clrMapOvr>' in xml else xml.index('</p:cSld>') + len('</p:cSld>')
            xml = xml[:fim] + TRANSICAO + t + xml[fim:]
            n = len(re.findall(r'<p:spTgt', t)) // 2
            print(item.filename, 'objetos animados:', n)
            dados = xml.encode('utf-8')
        zout.writestr(item, dados)
