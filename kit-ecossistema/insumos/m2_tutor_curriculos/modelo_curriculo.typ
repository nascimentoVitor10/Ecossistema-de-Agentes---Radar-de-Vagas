#let arquivo = sys.inputs.at("curriculo", default: "curriculo.json")
#let cv = json(arquivo)

#let meses = ("jan.", "fev.", "mar.", "abr.", "maio", "jun.", "jul.", "ago.", "set.", "out.", "nov.", "dez.")
#let mes-ano(valor) = if valor == none { "atual" } else {
  let partes = valor.split("-")
  meses.at(int(partes.at(1)) - 1) + " " + partes.at(0)
}
#let nomes-nivel = (basico: "básico", intermediario: "intermediário", avancado: "avançado", fluente: "fluente")
#let nomes-categoria = (tecnica: "Técnicas", ferramenta: "Ferramentas", comportamental: "Comportamentais", idioma: "Idiomas")
#let nomes-situacao = (cursando: "em andamento", concluido: "concluído", trancado: "trancado")
#let nomes-tipo = (emprego: "Emprego", estagio: "Estágio", monitoria: "Monitoria", iniciacao_cientifica: "Iniciação científica", voluntariado: "Voluntariado", freelance: "Freelance")

#let cor = rgb("#1F4E79")
#set document(title: "Currículo — " + cv.dados_pessoais.nome)
#set page(paper: "a4", margin: (x: 1.8cm, y: 1.5cm))
#set text(lang: "pt", region: "br", size: 10pt)
#set par(justify: true, leading: 0.5em)

#let secao(titulo) = block(above: 0.9em, below: 0.4em)[
  #text(size: 11pt, weight: "bold", fill: cor, upper(titulo))
  #v(-0.6em)
  #line(length: 100%, stroke: 0.5pt + cor)
]
#let periodo(inicio, fim) = text(size: 9pt, fill: luma(90))[#mes-ano(inicio) – #mes-ano(fim)]

#align(center)[
  #text(size: 18pt, weight: "bold", fill: cor, cv.dados_pessoais.nome)
  #v(-0.4em)
  #let contatos = (cv.dados_pessoais.cidade, cv.dados_pessoais.email)
  #if cv.dados_pessoais.telefone != none { contatos.push(cv.dados_pessoais.telefone) }
  #text(size: 9pt, (contatos + cv.dados_pessoais.links).join("  ·  "))
]

#if cv.objetivo != "" [
  #secao("Objetivo")
  #cv.objetivo
]

#if cv.resumo != "" [
  #secao("Resumo")
  #cv.resumo
]

#if cv.formacao.len() > 0 [
  #secao("Formação")
  #for f in cv.formacao [
    #grid(columns: (1fr, auto), [*#f.curso* — #f.instituicao (#nomes-situacao.at(f.situacao))], periodo(f.inicio, f.conclusao))
  ]
]

#if cv.experiencias.len() > 0 [
  #secao("Experiência")
  #for e in cv.experiencias [
    #grid(columns: (1fr, auto), [*#e.cargo* — #e.organizacao #text(size: 9pt, fill: luma(90))[(#nomes-tipo.at(e.tipo))]], periodo(e.inicio, e.fim))
    #for a in e.atividades [- #a]
    #for r in e.resultados [- #r]
    #if e.tecnologias.len() > 0 { text(size: 9pt)[_Tecnologias:_ #e.tecnologias.join(", ")] }
    #v(0.3em)
  ]
]

#if cv.projetos.len() > 0 [
  #secao("Projetos")
  #for p in cv.projetos [
    *#p.nome* — #p.descricao
    #for r in p.resultados [ #r.]
    #if p.tecnologias.len() > 0 { text(size: 9pt)[ _Tecnologias:_ #p.tecnologias.join(", ").] }
    #if p.link != none { text(size: 9pt)[ #link(p.link)] }
    #v(0.2em)
  ]
]

#if cv.habilidades.len() > 0 [
  #secao("Habilidades")
  #for (chave, titulo) in nomes-categoria {
    let itens = cv.habilidades.filter(h => h.categoria == chave)
    if itens.len() > 0 [*#titulo:* #itens.map(h => h.nome + " (" + nomes-nivel.at(h.nivel) + ")").join(", ") \ ]
  }
]

#if cv.idiomas.len() > 0 or cv.certificacoes.len() > 0 [
  #secao("Idiomas e certificações")
  #if cv.idiomas.len() > 0 [*Idiomas:* #cv.idiomas.map(i => i.idioma + " (" + nomes-nivel.at(i.nivel) + ")").join(", ") \ ]
  #if cv.certificacoes.len() > 0 [*Certificações:* #cv.certificacoes.map(c => c.nome + " — " + c.emissor + ", " + str(c.ano)).join("; ")]
]
