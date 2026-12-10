import re
import unicodedata

NIVEIS = {'nenhum': 0, 'basico': 1, 'intermediario': 2, 'avancado': 3, 'fluente': 3}
NOME_NIVEL = ['nenhum','basico','intermediario','avancado']

def chave(s: str) -> str:
    # O modelo às vezes devolve nomes em snake_case ("atendimento_ao_usuario"); "_" vale como espaço.
    s = s.replace('_', ' ')
    return ' '.join(''.join(c for c in unicodedata.normalize('NFKD', s.casefold()) if not unicodedata.combining(c)).split())

# Equivalências de competência, não inferência de domínio de tecnologias adjacentes.
GRUPOS = {
    'SQL': ['PostgreSQL','SQL Server','MySQL','Bancos de dados relacionais','Banco de dados relacional','Banco de dados relacionais','consultas SQL'],
    'Python': ['linguagem Python'], 'Power BI': ['PowerBI'], 'Git': ['versionamento com Git'],
    'Estatística': ['Estatística descritiva','Fundamentos de estatística'],
    'Redes de computadores': ['Redes','TCP/IP','Redes TCP/IP'],
    'Shell script': ['Shell','Bash','scripts em Shell'], 'Inglês': ['Inglês técnico','Inglês para leitura'],
    'Apache Airflow': ['Airflow'], 'Comunicação': ['Boa comunicação','Comunicação oral e escrita','Comunicação escrita','Boa comunicação escrita','Boa comunicação com usuários'],
    'Machine learning': ['Aprendizado de máquina','Fundamentos de machine learning'],
    'Testes automatizados': ['Automação de testes'], 'APIs REST': ['API REST','REST APIs'],
    'Atendimento ao usuário': ['Suporte ao usuário'], 'CI/CD': ['Integração e entrega contínuas'],
    'pandas': ['Pandas'], 'Docker': [], 'Linux': [], 'Excel': [], 'Java': [], 'Django': [],
}
ALIASES = {chave(a): canon for canon, aliases in GRUPOS.items() for a in [canon,*aliases]}

def canonico(nome: str) -> str:
    nome = re.sub(r'\s+(básic[oa]|basic[oa]|intermediári[oa]|intermediari[oa]|avançad[oa]|avancad[oa])$', '', nome.strip(), flags=re.I)
    # "Noções de X", "Fundamentos de X", "Conhecimento em X" falam do nível (já em nivel_minimo), não da habilidade.
    nome = re.sub(r'^(no[çc][õo]es|fundamentos|conhecimentos?)\s+(de|em|sobre)\s+', '', nome.strip(), flags=re.I)
    return ALIASES.get(chave(nome), nome.strip())

def alternativas(nome: str) -> list[str]:
    return list({chave(canonico(s)): canonico(s) for s in re.split(r'\s+ou\s+', nome, flags=re.I) if s.strip()}.values())

def assinatura(nome: str) -> tuple[str,...]:
    return tuple(sorted(chave(s) for s in alternativas(nome)))

def inventario(cv):
    """Só habilidades/idiomas com nível declarado; mantém o nome original para o contrato."""
    resultado = {}
    for nome,nivel in [(h.nome,h.nivel) for h in cv.habilidades]+[(i.idioma,i.nivel) for i in cv.idiomas]:
        k=chave(canonico(nome)); n=NIVEIS[nivel]
        if k not in resultado or n>resultado[k][0]: resultado[k]=(n,nome)
    return resultado
