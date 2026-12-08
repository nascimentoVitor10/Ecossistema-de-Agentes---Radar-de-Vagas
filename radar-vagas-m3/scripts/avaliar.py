"""Avalia ranking de baseline ou extrator real contra as anotações prévias.
Execute na raiz: python scripts/avaliar.py [--live]
"""
import argparse
import itertools
import json
from pathlib import Path
from carreira_contratos import ConjuntoVagas,Curriculo,carregar
from radar_vagas.extracao import ExtratorAnotado
from radar_vagas.modelos import Entrada
from radar_vagas.normalizacao import assinatura
from radar_vagas.nucleo import executar,normalizar,resolver_filtros
from radar_vagas.relatorios import gravar

ROOT=Path('casos_teste'); CAT=Path('insumos/m3_radar_vagas/conjunto_vagas.json')
def conjunto(reqs):
    return {(assinatura(r.habilidade),r.nivel_minimo,r.obrigatorio) for r in normalizar(reqs)}

def metricas_ranking(r,esperado):
    ids=[a.id_vaga for a in r.avaliacoes];pos={id_:i for i,id_ in enumerate(ids)}
    pares=list(itertools.combinations(esperado,2)); acertos=sum(pos[a]<pos[b] for a,b in pares)
    return {'recomendada':r.id_vaga_recomendada,'nota_primeira':r.avaliacoes[0].nota,'pares_concordantes':acertos,'pares_total':len(pares),'intersecao_top5':len(set(ids[:5])&set(esperado)), 'top5':ids[:5]}

def main():
    p=argparse.ArgumentParser();p.add_argument('--live',action='store_true');args=p.parse_args()
    cat=carregar(CAT,ConjuntoVagas);gold=ExtratorAnotado(ROOT/'requisitos_anotados.json',cat)
    hip=json.loads((ROOT/'rankings_esperados.json').read_text());modo='baseline_anotado';extra=None
    if args.live:
        from radar_vagas.cli import servico
        sv=servico();modo=sv.cfg.modelo; tp=fp=fn=0; casos=[];vs=[]
        for v in cat.vagas:
            anot=conjunto(gold(v));reqs=sv.extrator(v);pred=conjunto(reqs)
            a,b,c=len(anot&pred),len(pred-anot),len(anot-pred);tp+=a;fp+=b;fn+=c
            casos.append({'id_vaga':v.id_vaga,'tp':a,'fp':b,'fn':c,'faltaram':[str(x) for x in sorted(anot-pred,key=str)],'extras':[str(x) for x in sorted(pred-anot,key=str)]})
            vs.append(v.model_copy(update={'requisitos':reqs}))
        extra={'tp':tp,'fp':fp,'fn':fn,'precisao':tp/(tp+fp) if tp+fp else None,'revocacao':tp/(tp+fn) if tp+fn else None,'casos':casos}
        cat=cat.model_copy(update={'vagas':vs})
    resultado={'modo':modo,'extracao':extra,'ranking':{}}
    for id_ in ('f01','f02','f03'):
        e=Entrada(curriculo=carregar(f'exemplos/{id_}/curriculo.json',Curriculo),conjunto_vagas=cat)
        s=sv.executar(e) if args.live else executar(e,gold)
        resultado['ranking'][id_]=metricas_ranking(s.relatorio_aderencia,hip[id_])
        resultado['ranking'][id_]['lacunas']=len(s.lacunas.itens)
        resultado['ranking'][id_]['verificador']='aprovado (checagem dentro do núcleo)'
        gravar(s,Path('saidas_llm' if args.live else 'saidas')/id_,resolver_filtros(e),modo)
    nome='resultado_llm.json' if args.live else 'resultado_baseline.json'
    (ROOT/nome).write_text(json.dumps(resultado,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps(resultado,ensure_ascii=False,indent=2))
if __name__=='__main__':main()
