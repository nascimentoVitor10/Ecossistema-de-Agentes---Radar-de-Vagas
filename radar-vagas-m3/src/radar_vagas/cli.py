import argparse
import sys
import uuid
from pathlib import Path
from carreira_contratos import Curriculo, ConjuntoVagas, PerfilCarreira, identificar, ler_json, carregar
from .modelos import Entrada,Filtros
from .nucleo import executar,resolver_filtros
from .extracao import ExtratorAnotado,conjunto_textos
from .relatorios import gravar

CATALOGO=Path('insumos/m3_radar_vagas/conjunto_vagas.json')
ANOTACOES=Path('casos_teste/requisitos_anotados.json')

def servico():
    from .config import carregar_config
    from .agno_runtime import ServicoAgno
    cfg=carregar_config();return ServicoAgno(cfg)

def ler_entradas(arquivos,extrator,catalogo=None,regime=None,nivel=None):
    docs={};textos=[]
    for p in arquivos:
        p=Path(p)
        if p.suffix.lower()=='.txt':textos.append((p.stem,p.read_text(encoding='utf-8-sig')));continue
        d=ler_json(p); tipos=identificar(d)
        if len(tipos)!=1 or tipos[0] not in ('Curriculo','ConjuntoVagas','PerfilCarreira'):raise ValueError(f'Entrada inválida: {p}')
        t=tipos[0]
        if t in docs:raise ValueError(f'Documento repetido: {t}')
        docs[t]={'Curriculo':Curriculo,'ConjuntoVagas':ConjuntoVagas,'PerfilCarreira':PerfilCarreira}[t].model_validate(d)
    if 'Curriculo' not in docs:raise ValueError('Informe o Curriculo.')
    if textos and 'ConjuntoVagas' in docs:raise ValueError('Use conjunto JSON ou arquivos TXT, não ambos.')
    c=docs.get('ConjuntoVagas')
    if textos:c=conjunto_textos(textos,docs['Curriculo'].cabecalho.id_formando,extrator,catalogo,regime,nivel)
    if c is None:raise ValueError('Informe um ConjuntoVagas ou arquivos TXT.')
    return Entrada(curriculo=docs['Curriculo'],conjunto_vagas=c,perfil_carreira=docs.get('PerfilCarreira'))

def main(argv=None):
    p=argparse.ArgumentParser(prog='radar-vagas');sub=p.add_subparsers(dest='cmd',required=True)
    for cmd in ('executar','conversar'):
        s=sub.add_parser(cmd);s.add_argument('--entrada',nargs='+',required=True,type=Path);s.add_argument('--saida',type=Path,required=True)
        s.add_argument('--regime',nargs='*',choices=['presencial','hibrido','remoto']);s.add_argument('--cidade',nargs='*')
        s.add_argument('--nivel',nargs='*',choices=['estagio','trainee','junior','pleno','senior']);s.add_argument('--regime-texto',choices=['presencial','hibrido','remoto']);s.add_argument('--nivel-texto',choices=['estagio','trainee','junior','pleno','senior'])
        if cmd=='executar':s.add_argument('--modo-anotado',action='store_true',help='Baseline/teste sem LLM para as vagas originais do kit.')
    s=sub.add_parser('servir');s.add_argument('--porta',type=int)
    args=p.parse_args(argv)
    try:
        if args.cmd=='servir':
            from .servidor import criar_agent_os
            sv=servico();os_=criar_agent_os(sv);os_.serve(app=os_.get_app(),host='127.0.0.1',port=args.porta or sv.cfg.porta);return 0
        cat=carregar(CATALOGO,ConjuntoVagas) if CATALOGO.exists() else None
        anotado=getattr(args,'modo_anotado',False)
        if anotado:
            if cat is None:raise ValueError('Modo anotado exige o catálogo do kit na raiz do projeto.')
            ext=ExtratorAnotado(ANOTACOES,cat);sv=None;origem='baseline com requisitos anotados (sem LLM)'
        else:sv=servico();ext=sv.extrator;origem='Agno / '+sv.cfg.modelo
        e=ler_entradas(args.entrada,ext,cat,args.regime_texto,args.nivel_texto)
        f=Filtros(regimes=args.regime,cidades=args.cidade,niveis=args.nivel)
        saida=executar(e,ext,f) if anotado else sv.executar(e,f)
        gravar(saida,args.saida,resolver_filtros(e,f),origem)
        print(f'Recomendação: {saida.relatorio_aderencia.id_vaga_recomendada} | {len(saida.relatorio_aderencia.avaliacoes)} vagas | {origem}\nArquivos: {args.saida}')
        if args.cmd=='conversar':
            # Só o resumo vai para o contexto; o explicador busca o detalhe de cada vaga pelas tools.
            id_sessao=str(uuid.uuid4());estado={'resumo':sv.resumo_dict(saida.relatorio_aderencia.cabecalho.id_formando)}
            print('Sessão:',id_sessao,'(digite /fim para sair)')
            primeira=True
            while True:
                try: msg=input('Você: ').strip()
                except (EOFError,KeyboardInterrupt):break
                if msg=='/fim':break
                if not msg:continue
                kw={'session_state':estado} if primeira else {}
                print(sv.conversador.run(msg,session_id=id_sessao,**kw).content);primeira=False
        return 0
    except (ValueError,OSError,ImportError) as e:
        print('Erro:',e,file=sys.stderr);return 2

if __name__=='__main__':raise SystemExit(main())
