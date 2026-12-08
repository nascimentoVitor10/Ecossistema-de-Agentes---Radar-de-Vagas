"""Funções puras: nenhuma chamada a LLM no cálculo, ranking ou lacunas."""
from collections import Counter
from fractions import Fraction
from carreira_contratos import (Requisito, AvaliacaoVaga, RelatorioAderencia, Lacuna, Lacunas, novo_cabecalho)
from carreira_contratos.verificar import verificar
from .modelos import Entrada, Filtros, Saida
from .normalizacao import chave, alternativas, assinatura, inventario, NIVEIS, NOME_NIVEL

class SemVagaElegivel(ValueError): pass

def resolver_filtros(entrada: Entrada, filtros: Filtros | None = None) -> Filtros:
    p=entrada.perfil_carreira; f=filtros or Filtros()
    return Filtros(regimes=f.regimes if f.regimes is not None else (p.preferencias_regime if p else []),
        cidades=f.cidades if f.cidades is not None else (p.preferencias_cidades if p else []),
        niveis=f.niveis if f.niveis is not None else ([p.nivel_pretendido] if p else []))

def elegivel(vaga, filtros):
    cidade=chave(vaga.cidade).split(' - ')[0]
    return ((not filtros.regimes or vaga.regime in filtros.regimes) and
            (not filtros.cidades or cidade in [chave(c).split(' - ')[0] for c in filtros.cidades]) and
            (not filtros.niveis or vaga.nivel in filtros.niveis))

def validar_entrada(entrada):
    id_=entrada.curriculo.cabecalho.id_formando
    for doc in [entrada.conjunto_vagas,entrada.perfil_carreira]:
        if doc and doc.cabecalho.id_formando not in ('kit',id_): raise ValueError('Identificadores de formando incompatíveis.')

def normalizar(requisitos):
    unicos={}
    for r in requisitos:
        alts=alternativas(r.habilidade); k=assinatura(r.habilidade)
        if not k: raise ValueError('Habilidade vazia após normalização.')
        r=r.model_copy(update={'habilidade':' ou '.join(alts)})
        if k in unicos:
            a=unicos[k]; nivel=max([a.nivel_minimo,r.nivel_minimo],key=lambda n:NIVEIS[n or 'nenhum'])
            r=Requisito(habilidade=a.habilidade, descricao=a.descricao+' | '+r.descricao,
              nivel_minimo=nivel, obrigatorio=a.obrigatorio or r.obrigatorio)
        unicos[k]=r
    if not unicos: raise ValueError('Vaga sem requisitos; não é possível pontuar.')
    return list(unicos.values())

def comparar_requisito(r, inv):
    # OR: basta uma alternativa; empate prefere nome lexical para estabilidade.
    opcoes=alternativas(r.habilidade)
    n,nome=max((inv.get(chave(s),(0,s)) for s in opcoes),key=lambda x:(x[0],chave(x[1])))
    minimo=NIVEIS[r.nivel_minimo or 'basico']
    return min(Fraction(n,minimo),Fraction(1)), n, nome, minimo

def avaliar(vaga, inv):
    pontos=Fraction(0); pesos=0; atendidos=[]; parciais=[]; faltantes=[]; gaps=[]
    for r in vaga.requisitos:
        fracao,n,nome,minimo=comparar_requisito(r,inv)
        w=3 if r.obrigatorio else 1; pontos+=w*fracao; pesos+=w
        rotulo=r.habilidade
        if fracao==1: atendidos.append(rotulo)
        else:
            (parciais if n else faltantes).append(rotulo)
            gaps.append((nome,n,minimo,r.obrigatorio,vaga.id_vaga))
    nota=int(100*pontos/pesos+Fraction(1,2))
    justificativa=(f'Vaga {vaga.id_vaga}: {nota}/100 pela fórmula ponderada. '
      f'Atendidos ({len(atendidos)}): {", ".join(atendidos) or "nenhum"}; '
      f'parciais ({len(parciais)}): {", ".join(parciais) or "nenhum"}; '
      f'não evidenciados ({len(faltantes)}): {", ".join(faltantes) or "nenhum"}. '
      'Fonte: requisitos da vaga e habilidades/idiomas declarados no currículo.')
    return AvaliacaoVaga(id_vaga=vaga.id_vaga,nota=nota,requisitos_atendidos=atendidos,
      requisitos_parciais=parciais,requisitos_faltantes=faltantes,justificativa=justificativa),gaps

def consolidar(gaps):
    grupos={}
    for nome,n,minimo,obrigatorio,id_ in gaps:
        k=chave(nome); g=grupos.setdefault(k,{'nome':nome,'n':n,'minimo':minimo,'obrig':set(),'ids':set()})
        g['minimo']=max(g['minimo'],minimo); g['ids'].add(id_)
        if obrigatorio:g['obrig'].add(id_)
    itens=[]
    for g in grupos.values():
        freq=len(g['ids']); o=len(g['obrig']); prioridade='alta' if o>=2 else 'media' if o or freq>=2 else 'baixa'
        l=Lacuna(habilidade=g['nome'],nivel_atual=NOME_NIVEL[g['n']],nivel_necessario=NOME_NIVEL[g['minimo']],
          prioridade=prioridade,obrigatoria=bool(o),frequencia=freq,vagas_relacionadas=sorted(g['ids']))
        itens.append((l,o))
    ordem={'alta':0,'media':1,'baixa':2}
    return [l for l,_ in sorted(itens,key=lambda t:(ordem[t[0].prioridade],-t[1],-t[0].frequencia,chave(t[0].habilidade)))]

def frequencias(vagas):
    c=Counter(); nomes={}
    for v in vagas:
        locais={chave(a):a for r in v.requisitos for a in alternativas(r.habilidade)}
        c.update(locais.keys()); nomes.update(locais)
    return [(nomes[k],n) for k,n in sorted(c.items(),key=lambda t:(-t[1],t[0]))]

def extrair(entrada, extrator):
    validar_entrada(entrada)
    return [v.model_copy(update={'requisitos':v.requisitos or extrator(v)}) for v in entrada.conjunto_vagas.vagas]

def estruturar(vagas):
    return [v.model_copy(update={'requisitos':normalizar(v.requisitos)}) for v in vagas]

def comparar(entrada,vagas):
    inv=inventario(entrada.curriculo)
    return [avaliar(v,inv) for v in vagas]

def ranquear(vagas,comparacoes,filtros):
    avs=sorted([a for a,_ in comparacoes],key=lambda a:(-a.nota,a.id_vaga))
    ids={v.id_vaga for v in vagas if elegivel(v,filtros)}
    recomendada=next((a for a in avs if a.id_vaga in ids),None)
    if recomendada is None: raise SemVagaElegivel('Nenhuma vaga satisfaz os filtros. RelatorioAderencia exige uma recomendação; ajuste os filtros.')
    return avs,recomendada

def finalizar(entrada,vagas,comparacoes,ranking,filtros):
    avs,rec=ranking; id_=entrada.curriculo.cabecalho.id_formando; cab=novo_cabecalho('radar_vagas',id_)
    r=RelatorioAderencia(cabecalho=cab,vagas_estruturadas=vagas,avaliacoes=avs,id_vaga_recomendada=rec.id_vaga,
      justificativa_recomendacao=f'{rec.id_vaga} tem a maior nota entre vagas elegíveis ({rec.nota}/100); empate por ID. Filtros: {filtros.model_dump_json()}. '+rec.justificativa,
      competencias_mais_pedidas=[n for n,_ in frequencias(vagas)])
    l=Lacunas(cabecalho=cab,id_vaga_alvo=rec.id_vaga,itens=consolidar([g for _,gs in comparacoes for g in gs]))
    result=Saida(relatorio_aderencia=r,lacunas=l)
    check=verificar('radar_vagas',{'Curriculo':entrada.curriculo,'ConjuntoVagas':entrada.conjunto_vagas},{'RelatorioAderencia':r,'Lacunas':l})
    if check.erros: raise ValueError('; '.join(check.erros))
    return result

def executar(entrada: Entrada, extrator, filtros: Filtros | None=None) -> Saida:
    f=resolver_filtros(entrada,filtros); vagas=estruturar(extrair(entrada,extrator)); comps=comparar(entrada,vagas)
    return finalizar(entrada,vagas,comps,ranquear(vagas,comps,f),f)
