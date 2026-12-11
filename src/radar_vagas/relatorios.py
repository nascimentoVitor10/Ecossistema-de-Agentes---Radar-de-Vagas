from pathlib import Path
from carreira_contratos import salvar
from .nucleo import frequencias, elegivel

def markdown(saida, filtros, origem):
    r=saida.relatorio_aderencia; l=saida.lacunas; vagas={v.id_vaga:v for v in r.vagas_estruturadas}
    def cel(s): return str(s).replace('|','\\|').replace('\n',' ')
    linhas=['# Radar de vagas',f'Formando: {r.cabecalho.id_formando} · origem: {origem}',
      '', '## Recomendação',r.justificativa_recomendacao,'', '## Ranking (todas as vagas)',
      '| Posição | ID | Título | Nota | Elegível |','|---:|---|---|---:|---|']
    for i,a in enumerate(r.avaliacoes,1):
        v=vagas[a.id_vaga]; linhas.append(f'| {i} | {cel(a.id_vaga)} | {cel(v.titulo)} | {a.nota} | {"Sim" if elegivel(v,filtros) else "Não"} |')
    linhas += ['', '## Lacunas (vagas elegíveis, por prioridade)','| Habilidade | Atual | Necessário | Prioridade | Frequência | Obrigatória | Vagas |','|---|---|---|---|---:|---|---|']
    for x in l.itens: linhas.append(f'| {cel(x.habilidade)} | {x.nivel_atual} | {x.nivel_necessario} | {x.prioridade} | {x.frequencia} | {x.obrigatoria} | {cel(", ".join(x.vagas_relacionadas))} |')
    linhas += ['', '## Competências mais pedidas (vagas distintas)']+[f'- {n}: {q}' for n,q in frequencias(r.vagas_estruturadas)]
    linhas += ['', '## Justificativas por vaga']
    for a in r.avaliacoes:
        linhas += [f'### {a.id_vaga} — {vagas[a.id_vaga].titulo}',a.justificativa,'**Requisitos e trechos de origem:**']
        linhas += [f'- {x.habilidade} ({"obrigatório" if x.obrigatorio else "desejável"}; {x.nivel_minimo or "nível não informado"}): {x.descricao}' for x in vagas[a.id_vaga].requisitos]
    return '\n'.join(linhas)+'\n'

def gravar(saida,pasta,filtros,origem):
    pasta=Path(pasta); pasta.mkdir(parents=True,exist_ok=True)
    salvar(saida.relatorio_aderencia,pasta/'relatorio_aderencia.json'); salvar(saida.lacunas,pasta/'lacunas.json')
    (pasta/'relatorio.md').write_text(markdown(saida,filtros,origem),encoding='utf-8')
