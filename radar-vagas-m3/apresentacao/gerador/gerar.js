// Apresentação final do Módulo 3 (Radar de vagas), no estilo do modelo do professor
// (layout "editorial", paleta "teal" do catálogo). Objetos com nome "aN-..." recebem
// animação de entrada no pós-processamento (animar.py), na ordem N.
const path = require("path");
const pptxgen = require("pptxgenjs");
const { applyTheme } = require(process.env.PPTX_SKILL + "/scripts/apply_theme.js");

const SAIDA = process.argv[2] || "apresentacao_radar_vagas.pptx";
const LOGO_BRANCO = path.join(__dirname, "assets", "logo_ifes_branco.png");

// Paleta "teal" do modelo (assets/typan/themes/palettes.typ), mais um verde para "esperado".
const THEME = {
  name: "Radar de vagas (teal)",
  headFontFace: "Cambria",
  bodyFontFace: "Calibri",
  colors: {
    dk1: "02272B", lt1: "FFFFFF", dk2: "007777", lt2: "F0F9FA",
    accent1: "007777", accent2: "C65943", accent3: "506669",
    accent4: "DDF0F2", accent5: "C7DCDF", accent6: "1E7F5C",
    hlink: "007777", folHlink: "C65943",
  },
};

const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE"; // 13,333" x 7,5"
pres.title = "Módulo 3: Radar de vagas";
pres.subject = "Ecossistema de Agentes · Inteligência Artificial · Ifes Campus Serra";
pres.author = "Grupo do Módulo 3";
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
const C = pres.SchemeColor;
const TEAL = C.accent1, CORAL = C.accent2, MUTED = C.accent3, ALT = C.accent4, STROKE = C.accent5, GREEN = C.accent6;
const TEXT = C.text1, BG = C.background2, WHITE = C.background1;
const W = 13.333, MX = 0.75, CW = W - 2 * MX;
const MONO = "Consolas";

// ---------------------------------------------------------------- layouts
pres.defineSlideMaster({
  title: "CAPA",
  background: { color: TEAL },
  objects: [{ image: { x: W - 2.75, y: 0.5, w: 2.0, h: 0.8, path: LOGO_BRANCO, altText: "Logo do Ifes" } }],
});

pres.defineSlideMaster({
  title: "CONTEUDO",
  background: { color: BG },
  objects: [
    { placeholder: { options: { name: "kicker", type: "body", x: MX, y: 0.45, w: CW, h: 0.35, fontSize: 13, bold: true,
        color: TEAL, charSpacing: 2, margin: 0, valign: "top" }, text: "" } },
    { placeholder: { options: { name: "title", type: "title", x: MX, y: 0.82, w: CW, h: 1.15, fontSize: 30,
        fontFace: THEME.headFontFace, bold: true, color: TEXT, margin: 0, valign: "top", align: "left" }, text: "" } },
    { line: { x: MX, y: 2.08, w: CW, h: 0, line: { color: STROKE, width: 0.75 } } },
    { text: { text: "Módulo 3 · Radar de vagas", options: { x: W - MX - 4.3, y: 6.95, w: 3.75, h: 0.3, fontSize: 10,
        color: MUTED, align: "right", margin: 0 } } },
  ],
  slideNumber: { x: W - MX - 0.45, y: 6.95, w: 0.45, h: 0.3, fontSize: 10, color: MUTED, align: "right", margin: 0 },
});

pres.defineSlideMaster({ title: "ESCURO", background: { color: TEAL } });

// ---------------------------------------------------------------- ajudantes
function slideConteudo(secao, kicker, titulo, notas) {
  const s = pres.addSlide({ masterName: "CONTEUDO", sectionTitle: secao });
  s.addText(kicker.toUpperCase(), { placeholder: "kicker" });
  s.addText(titulo, { placeholder: "title" });
  if (notas) s.addNotes(notas);
  return s;
}

// Caixa com título e subtítulo (diagramas). destaque: caixa cheia em teal.
function caixa(s, nome, x, y, w, h, titulo, sub, o = {}) {
  const destaque = !!o.destaque;
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, {
    objectName: nome, x, y, w, h, rectRadius: 0.08,
    fill: { color: destaque ? TEAL : (o.fill || WHITE) },
    line: { color: destaque ? TEAL : (o.lineColor || TEAL), width: o.lineWidth || 1.25, dashType: o.dash || "solid" },
  });
  const runs = [{ text: titulo, options: { bold: true, fontSize: o.tamTitulo || 15, color: destaque ? WHITE : (o.corTitulo || TEXT), breakLine: !!sub } }];
  if (sub) runs.push({ text: sub, options: { fontSize: o.tamSub || 12, color: destaque ? WHITE : MUTED } });
  s.addText(runs, { objectName: nome + "-t", x, y, w, h, align: "center", valign: "middle", margin: 0.05, isTextBox: true,
    fontFace: THEME.bodyFontFace, paraSpaceAfter: 2 });
}

function seta(s, nome, x1, y1, x2, y2, o = {}) {
  const x = Math.min(x1, x2), y = Math.min(y1, y2);
  s.addShape(pres.shapes.LINE, {
    objectName: nome, x, y, w: Math.abs(x2 - x1), h: Math.abs(y2 - y1),
    flipH: x2 < x1, flipV: y2 < y1,
    line: { color: o.cor || MUTED, width: o.largura || 1.5, endArrowType: "triangle", dashType: o.dash || "solid" },
  });
}

function etiqueta(s, nome, x, y, w, texto, o = {}) {
  s.addText(texto, { objectName: nome, x, y, w, h: o.h || 0.3, fontSize: o.tam || 11, color: o.cor || MUTED,
    fontFace: o.mono ? MONO : THEME.bodyFontFace, align: o.align || "center", valign: "middle", margin: 0, isTextBox: true,
    italic: !!o.italic });
}

// Lista com rótulo em negrito: itens = [[rotulo, texto], ...]
function lista(s, nome, itens, x, y, w, h, tam = 18) {
  const runs = [];
  itens.forEach(([rot, txt], i) => {
    const ultimo = i === itens.length - 1;
    if (rot) runs.push({ text: rot + " ", options: { bold: true, bullet: { indent: 18 }, color: TEXT } });
    runs.push({ text: txt, options: rot ? { breakLine: !ultimo, color: TEXT } : { bullet: { indent: 18 }, breakLine: !ultimo, color: TEXT } });
  });
  s.addText(runs, { objectName: nome, x, y, w, h, fontSize: tam, valign: "top", margin: 0, paraSpaceAfter: 10, isTextBox: true });
}

// Cartão com número em círculo, título e texto.
function cartao(s, nome, x, y, w, h, num, titulo, texto, o = {}) {
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { objectName: nome, x, y, w, h, rectRadius: 0.1,
    fill: { color: o.fill || ALT }, line: { color: o.fill || ALT, width: 0.5 } });
  let ty = y + 0.3;
  if (num !== null && num !== undefined) {
    s.addShape(pres.shapes.OVAL, { objectName: nome + "-c", x: x + 0.3, y: y + 0.3, w: 0.5, h: 0.5, fill: { color: o.corNum || TEAL }, line: { color: o.corNum || TEAL } });
    s.addText(String(num), { objectName: nome + "-n", x: x + 0.3, y: y + 0.3, w: 0.5, h: 0.5, fontSize: 16, bold: true,
      color: WHITE, align: "center", valign: "middle", margin: 0, isTextBox: true });
    ty = y + 1.0;
  }
  s.addText(titulo, { objectName: nome + "-h", x: x + 0.3, y: ty, w: w - 0.6, h: 0.45, fontSize: o.tamTitulo || 19, bold: true,
    color: o.corTitulo || TEXT, margin: 0, valign: "top", isTextBox: true, fontFace: THEME.headFontFace });
  s.addText(texto, { objectName: nome + "-x", x: x + 0.3, y: ty + 0.5, w: w - 0.6, h: y + h - (ty + 0.5) - 0.2, fontSize: o.tamTexto || 15,
    color: TEXT, margin: 0, valign: "top", isTextBox: true, paraSpaceAfter: 4 });
}

// Painel "Por que importa" / "Causa e correção": fundo tingido, rótulo em negrito.
function painel(s, nome, x, y, w, h, rotulo, texto, cor = TEAL) {
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { objectName: nome, x, y, w, h, rectRadius: 0.08, fill: { color: cor, transparency: 88 }, line: { color: cor, width: 1 } });
  s.addText([{ text: rotulo, options: { bold: true, color: cor, breakLine: true, fontSize: 16 } }, { text: texto, options: { color: TEXT, fontSize: 17 } }],
    { objectName: nome + "-t", x: x + 0.3, y: y + 0.18, w: w - 0.6, h: h - 0.36, valign: "top", margin: 0, paraSpaceAfter: 6, isTextBox: true });
}

// Bloco de código claro com realce simples: linhas = [[ [texto, cor], ... ], ...]
function codigo(s, nome, x, y, w, h, linhas, tam = 15) {
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { objectName: nome, x, y, w, h, rectRadius: 0.06, fill: { color: WHITE }, line: { color: STROKE, width: 1 } });
  const runs = [];
  linhas.forEach((partes, i) => partes.forEach(([t, cor], j) => runs.push({ text: t, options: { color: cor || TEXT, breakLine: j === partes.length - 1 && i < linhas.length - 1 } })));
  s.addText(runs, { objectName: nome + "-t", x: x + 0.25, y: y + 0.2, w: w - 0.5, h: h - 0.4, fontFace: MONO, fontSize: tam, valign: "top", margin: 0, isTextBox: true });
}

// ================================================================= slides
// 0 · Capa
pres.addSection({ title: "Abertura" });
{
  const s = pres.addSlide({ masterName: "CAPA", sectionTitle: "Abertura" });
  s.addText("Módulo 3: Radar de vagas", { objectName: "a1-titulo", x: MX, y: 1.35, w: 9.5, h: 1.0, fontSize: 44, bold: true,
    fontFace: THEME.headFontFace, color: WHITE, margin: 0, valign: "top", isTextBox: true });
  s.addText("Qual vaga vale a candidatura, e o que estudar para as outras", { objectName: "a1-sub", x: MX, y: 2.4, w: 9.5, h: 0.5,
    fontSize: 22, italic: true, color: WHITE, margin: 0, isTextBox: true, fontFace: THEME.headFontFace });
  s.addShape(pres.shapes.LINE, { objectName: "a2c-fio", x: MX, y: 3.2, w: 1.8, h: 0, line: { color: WHITE, width: 1, transparency: 40 } });
  s.addText([
    { text: "Ecossistema de Agentes “Do diploma ao primeiro emprego”", options: { breakLine: true } },
    { text: "Inteligência Artificial", options: { breakLine: true } },
    { text: "Prof. Dr. Sérgio Nery Simões" },
  ], { objectName: "a2c-disc", x: MX, y: 3.4, w: 9, h: 1.05, fontSize: 17, color: WHITE, margin: 0, valign: "top", isTextBox: true, paraSpaceAfter: 2 });
  s.addText("Vitor do Nascimento Ramos  ·  Nome do integrante 2  ·  Nome do integrante 3", { objectName: "a3c-alunos", x: MX, y: 4.75, w: 11, h: 0.4,
    fontSize: 18, bold: true, color: WHITE, margin: 0, isTextBox: true });
  s.addText("Ifes · Campus Serra · Bacharelado em Sistemas de Informação · 11/12/2026", { objectName: "a3c-data", x: MX, y: 6.55, w: 11, h: 0.3,
    fontSize: 13, color: WHITE, margin: 0, isTextBox: true });
  s.addNotes("Abertura (cerca de 30 s). Apresentar o grupo e o módulo 3 do ecossistema: o Radar de vagas. Antes de apresentar, trocar os nomes dos integrantes 2 e 3.");
}

// 1 · O módulo (figura do ecossistema)
{
  const s = slideConteudo("Abertura", "O módulo", "O Radar de vagas é a ponte entre o currículo pronto e o plano de estudos",
    "Mostrar onde o módulo 3 fica no ecossistema. Recebe o currículo do módulo 2 e as vagas do kit (o perfil do módulo 1 é opcional). Entrega o relatório de aderência e as lacunas, que vão para o tutor de estudos (módulo 4). A vaga escolhida no ranking vira a VagaAlvo dos módulos 5 e 6.");
  const y1 = 3.55, bw = 1.45, bh = 1.0, gap = 0.72;
  const xs = [0, 1, 2, 3].map(i => MX + i * (bw + gap));
  caixa(s, "a1-m1", xs[0], y1, bw, bh, "Módulo 1", "Orientador de carreira", { tamTitulo: 13, tamSub: 11, lineColor: STROKE });
  caixa(s, "a1-m2", xs[1], y1, bw, bh, "Módulo 2", "Tutor de currículos", { tamTitulo: 13, tamSub: 11, lineColor: STROKE });
  seta(s, "a1-s12", xs[0] + bw, y1 + bh / 2, xs[1], y1 + bh / 2);
  caixa(s, "a2-kit", xs[2] + 0.1, 2.35, bw - 0.2, 0.55, "Kit", "30 vagas", { tamTitulo: 12, tamSub: 11, dash: "dash", lineColor: MUTED });
  seta(s, "a2-sk3", xs[2] + bw / 2, 2.9, xs[2] + bw / 2, y1, { cor: TEAL });
  etiqueta(s, "a2-lk3", xs[2] + bw / 2 + 0.05, 3.05, 1.6, "ConjuntoVagas", { align: "left", mono: true, tam: 10, cor: TEAL });
  caixa(s, "a2-m3", xs[2], y1, bw, bh, "Módulo 3", "Radar de vagas", { destaque: true, tamTitulo: 14, tamSub: 12 });
  seta(s, "a2-s23", xs[1] + bw, y1 + bh / 2, xs[2], y1 + bh / 2, { cor: TEAL, largura: 2 });
  etiqueta(s, "a2-l23", xs[1] + bw, y1 + bh / 2 - 0.34, gap, "Curriculo", { mono: true, tam: 9, cor: TEAL });
  caixa(s, "a3-m4", xs[3], y1, bw, bh, "Módulo 4", "Tutor de estudos", { tamTitulo: 13, tamSub: 11, lineColor: STROKE });
  seta(s, "a3-s34", xs[2] + bw, y1 + bh / 2, xs[3], y1 + bh / 2, { cor: TEAL, largura: 2 });
  etiqueta(s, "a3-l34", xs[2] + bw, y1 + bh / 2 - 0.34, gap, "Lacunas", { mono: true, tam: 9, cor: TEAL });
  const y2 = 5.55;
  caixa(s, "a3-m5", xs[1] + 0.4, y2, bw, 0.9, "Módulo 5", "Preparador de entrevistas", { tamTitulo: 13, tamSub: 11, lineColor: STROKE });
  caixa(s, "a3-m6", xs[3] - 0.4, y2, bw, 0.9, "Módulo 6", "Mentor de integração", { tamTitulo: 13, tamSub: 11, lineColor: STROKE });
  seta(s, "a3-s35", xs[2] + 0.45, y1 + bh, xs[1] + 0.4 + bw * 0.7, y2, { dash: "dash" });
  seta(s, "a3-s36", xs[2] + bw - 0.45, y1 + bh, xs[3] - 0.4 + bw * 0.3, y2, { dash: "dash" });
  etiqueta(s, "a3-lva", xs[2] - 0.1, 5.75, bw + 0.2, "vaga escolhida\nno ranking", { tam: 11, italic: true, h: 0.5 });
  lista(s, "a4-lista", [
    ["O que faz:", "compara o currículo com um conjunto de vagas, indica a mais adequada e lista o que falta."],
    ["Entradas:", "Curriculo (módulo 2) e ConjuntoVagas (kit); PerfilCarreira (módulo 1) é opcional."],
    ["Saídas:", "RelatorioAderencia e Lacunas, que seguem para o tutor de estudos."],
  ], 8.95, 2.45, 3.63, 4.2, 17);
}

// 2 · Problema
{
  const s = slideConteudo("Abertura", "Problema", "O formando junta dezenas de vagas e não sabe a quais se candidatar nem o que estudar",
    "Usuário, problema e objetivo. Reforçar: o módulo não busca vagas na internet nem se candidata; o formando traz as vagas.");
  lista(s, "a1-lista", [
    ["Usuário:", "o formando de Sistemas de Informação, com o currículo pronto e uma lista de vagas que copiou."],
    ["Problema:", "ler 30 anúncios e comparar cada requisito com o próprio currículo, à mão."],
    ["Objetivo:", "uma nota de 0 a 100 por vaga, a vaga recomendada com justificativa e as lacunas em ordem de prioridade."],
  ], MX, 2.45, 7.2, 3.8, 20);
  painel(s, "a2-painel", 8.5, 2.45, 4.08, 2.1, "Por que importa",
    "Candidatar-se às vagas erradas gasta tempo e desanima; estudar o que nenhuma vaga próxima pede também.");
  s.addText([{ text: "30", options: { fontSize: 54, bold: true, color: CORAL, fontFace: THEME.headFontFace } },
    { text: "  vagas no conjunto do kit, de dados, desenvolvimento, infraestrutura e suporte", options: { fontSize: 15, color: MUTED } }],
    { objectName: "a3-num", x: 8.5, y: 4.85, w: 4.08, h: 1.2, margin: 0, valign: "middle", isTextBox: true });
}

// 3 · Método: visão geral
pres.addSection({ title: "Método e arquitetura" });
{
  const s = slideConteudo("Método e arquitetura", "Método", "O modelo de linguagem só extrai os requisitos; a nota sai de código determinístico",
    "Esta é a figura mais importante. Da esquerda para a direita: o currículo e as vagas entram; o agente extrator lê cada anúncio e devolve os requisitos em saída estruturada, com o trecho literal da vaga; a normalização usa um dicionário de sinônimos; a comparação, o ranking e as lacunas são Python puro. O modelo nunca calcula a nota.");
  const etapas = [
    ["Entrada", "currículo + 30 vagas", false],
    ["Extração", "agente extrator", true],
    ["Normalização", "dicionário de sinônimos", false],
    ["Comparação", "nota de 0 a 100", false],
    ["Ranking", "filtros e recomendação", false],
    ["Consolidação", "lacunas priorizadas", false],
    ["Saída", "JSON validado", false],
  ];
  const n = etapas.length, gap = 0.32, bw = (CW - (n - 1) * gap) / n, y = 3.35, bh = 1.25;
  etapas.forEach(([t, sub, llm], i) => {
    const x = MX + i * (bw + gap);
    const borda = (i === 0 || i === n - 1) ? { lineColor: MUTED, dash: "dash" } : {};
    caixa(s, `a${i + 1}${i ? "c" : ""}-e${i}`, x, y, bw, bh, t, sub, { tamTitulo: 15, tamSub: 12, destaque: llm, ...borda });
    if (i > 0) seta(s, `a${i + 1}c-s${i}`, x - gap, y + bh / 2, x, y + bh / 2, { cor: TEAL });
  });
  // chave: modelo x código
  const xLLM = MX + 1 * (bw + gap);
  etiqueta(s, "a8-llm", xLLM - 0.4, y - 0.5, bw + 0.8, "modelo de linguagem", { cor: TEAL, tam: 13, italic: true });
  const xc0 = MX + 2 * (bw + gap), xc1 = MX + 5 * (bw + gap) + bw;
  s.addShape(pres.shapes.LINE, { objectName: "a8-chave", x: xc0, y: y + bh + 0.3, w: xc1 - xc0, h: 0, line: { color: CORAL, width: 2 } });
  etiqueta(s, "a8-cod", xc0, y + bh + 0.38, xc1 - xc0, "Python determinístico: mesma entrada, mesma nota", { cor: CORAL, tam: 14, italic: true, h: 0.35 });
  s.addText([
    { text: "Guardas no extrator: ", options: { bold: true } },
    { text: "o trecho de cada requisito precisa existir literalmente na vaga; se não existir, o agente recebe o erro e tenta mais uma vez." },
  ], { objectName: "a9-guarda", x: MX, y: 5.75, w: CW, h: 0.7, fontSize: 17, color: TEXT, margin: 0, valign: "top", isTextBox: true });
}

// 4 · Construção
{
  const s = slideConteudo("Método e arquitetura", "Método", "O módulo foi construído em quatro etapas, com o cálculo testado antes dos agentes",
    "Contar a ordem de construção: primeiro entender o contrato; depois o núcleo em código, testado com requisitos anotados à mão; depois os agentes do Agno; por fim a avaliação com o modelo real.");
  const itens = [
    ["Estudo", "contrato, kit, caderno do módulo e documentação do Agno"],
    ["Núcleo", "nota, ranking, filtros e lacunas em Python, testados com 30 vagas anotadas à mão"],
    ["Agentes", "extrator com saída estruturada, explicador com tools, workflow e AgentOS"],
    ["Avaliação", "178 testes automatizados e medição da extração com o modelo real"],
  ];
  const gap = 0.35, cw = (CW - 3 * gap) / 4;
  itens.forEach(([t, x], i) => cartao(s, `a${i + 1}${i ? "c" : ""}-c${i}`, MX + i * (cw + gap), 2.5, cw, 3.6, i + 1, t, x, { tamTexto: 16 }));
}

// 5 · Arquitetura
{
  const s = slideConteudo("Método e arquitetura", "Arquitetura", "Um workflow de cinco etapas no Agno, com dois agentes e o cálculo em Python",
    "O workflow do Agno tem cinco etapas; só a primeira chama o modelo. O explicador é um segundo agente, que conversa sobre o resultado usando tools que leem o que já foi calculado. Tudo é servido pelo AgentOS, com sessões em SQLite. Modelo: gpt-oss-120b na camada gratuita do Groq.");
  // entrada
  caixa(s, "a1-ent", MX, 3.0, 1.35, 1.3, "Entrada", "Curriculo + ConjuntoVagas", { tamTitulo: 14, tamSub: 11, lineColor: MUTED, dash: "dash" });
  // workflow
  const wx = MX + 1.75, wy = 2.4, ww = 5.95, wh = 2.6;
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { objectName: "a2-wf", x: wx, y: wy, w: ww, h: wh, rectRadius: 0.08, fill: { color: ALT }, line: { color: TEAL, width: 1.25, dashType: "dash" } });
  etiqueta(s, "a2-wft", wx, wy + 0.1, ww, "Workflow do Agno “Radar de vagas”", { cor: TEAL, tam: 13, italic: true });
  seta(s, "a2-s0", MX + 1.35, 3.65, wx, 3.65, { cor: TEAL });
  caixa(s, "a2-ext", wx + 0.3, wy + 0.55, 2.2, 0.95, "Agente extrator", "saída estruturada", { destaque: true, tamTitulo: 14, tamSub: 11 });
  ["Normalização", "Comparação", "Ranking", "Consolidação"].forEach((t, i) => {
    caixa(s, "a2-p" + i, wx + 2.75 + (i % 2) * 1.55, wy + 0.55 + Math.floor(i / 2) * 0.62, 1.4, 0.48, t, null, { tamTitulo: 12, lineColor: STROKE });
  });
  etiqueta(s, "a2-py", wx + 2.75, wy + 1.85, 2.95, "Python (nucleo.py)", { tam: 11, mono: true });
  etiqueta(s, "a2-mod", wx + 0.3, wy + 1.6, 2.2, "groq:openai/gpt-oss-120b", { tam: 10, mono: true, cor: TEAL });
  // saída
  caixa(s, "a3-sai", wx + ww + 0.4, 3.0, 1.45, 1.3, "Saída", "Relatorio­Aderencia + Lacunas", { tamTitulo: 14, tamSub: 11, lineColor: MUTED, dash: "dash" });
  seta(s, "a3-s1", wx + ww, 3.65, wx + ww + 0.4, 3.65, { cor: TEAL });
  // explicador
  caixa(s, "a4-expl", wx, 5.4, 2.7, 1.05, "Agente explicador", "conversa no AgentOS", { destaque: true, tamTitulo: 14, tamSub: 11 });
  caixa(s, "a4-tools", wx + 3.15, 5.4, 2.8, 1.05, "Tools de leitura", "resumo · ver_vaga · ver_lacunas", { tamTitulo: 13, tamSub: 11, lineColor: TEAL });
  seta(s, "a4-s2", wx + 2.7, 5.92, wx + 3.15, 5.92, { cor: TEAL });
  seta(s, "a4-s3", wx + ww + 0.4 + 0.72, 4.3, wx + 5.95, 5.6, { dash: "dash" });
  lista(s, "a5-lista", [
    [null, "Agno e AgentOS (Agno, 2026), sessões em SQLite"],
    [null, "O explicador só lê: nunca muda uma nota"],
    [null, "Erro 429: até 3 novas tentativas"],
  ], 10.05, 4.65, 2.55, 2.1, 14);
}

// 6 · Caso f01
{
  const s = slideConteudo("Método e arquitetura", "Um caso do kit", "Com a formanda f01, a vaga v04 chega a 100 porque ela cumpre todos os requisitos",
    "Caso concreto antes da regra geral. A f01 tem SQL, Python, pandas e Estatística em nível intermediário. Na v04, cumpre os 4 obrigatórios e os 2 desejáveis: 14 de 14 pontos. Na v25, cumpre os obrigatórios, mas não tem Docker nem testes automatizados, que são desejáveis: 12 de 14, nota 86.");
  const passos = [
    ["Entrada", "f01: SQL, Python, pandas e Estatística intermediários; 30 vagas do kit"],
    ["Extração", "v04: 4 requisitos obrigatórios e 2 desejáveis, cada um com o trecho do anúncio"],
    ["Comparação", "v04: 14 de 14 pontos, nota 100\nv25: 12 de 14, nota 86 (faltam Docker e testes)"],
    ["Saída", "recomendada v04; primeira lacuna: SQL avançado, pedido em 3 vagas"],
  ];
  const gap = 0.35, cw = (CW - 3 * gap) / 4;
  passos.forEach(([t, x], i) => {
    cartao(s, `a${i + 1}-p${i}`, MX + i * (cw + gap), 2.4, cw, 2.75, null, t, x, { tamTexto: 15, corTitulo: TEAL });
    if (i > 0) seta(s, `a${i + 1}-s${i}`, MX + i * (cw + gap) - gap + 0.04, 3.77, MX + i * (cw + gap) - 0.04, 3.77, { cor: TEAL });
  });
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { objectName: "a5-f", x: MX, y: 5.45, w: CW, h: 1.15, rectRadius: 0.08, fill: { color: WHITE }, line: { color: STROKE, width: 1 } });
  s.addText([
    { text: "nota = 100 × Σ peso × crédito ÷ Σ peso", options: { bold: true, fontFace: THEME.headFontFace, fontSize: 22, color: TEXT, breakLine: true } },
    { text: "peso 3 para obrigatório e 1 para desejável; crédito = nível do currículo ÷ nível pedido, no máximo 1", options: { fontSize: 15, color: MUTED } },
  ], { objectName: "a5-ft", x: MX + 0.3, y: 5.5, w: CW - 0.6, h: 1.05, align: "center", valign: "middle", margin: 0, isTextBox: true });
}

// 7 · Contrato
{
  const s = slideConteudo("Método e arquitetura", "Contrato", "As saídas seguem o contrato e passam no verificador para f01, f02 e f03",
    "Trecho real de saidas/f01/relatorio_aderencia.json. Toda saída é validada pelos modelos Pydantic do kit e passa pelo verificador dentro do próprio núcleo antes de ser gravada ou devolvida pela rota POST /contrato/executar.");
  codigo(s, "a1-json", MX, 2.4, 6.4, 3.75, [
    [["{"]],
    [["  \"id_vaga\"", TEAL], [": "], ["\"v25\"", CORAL], [","]],
    [["  \"nota\"", TEAL], [": "], ["86", TEXT], [","]],
    [["  \"requisitos_atendidos\"", TEAL], [": ["], ["\"Python\"", CORAL], [", "], ["\"SQL\"", CORAL], [","]],
    [["      "], ["\"pandas\"", CORAL], [", "], ["\"Git\"", CORAL], ["],"]],
    [["  \"requisitos_parciais\"", TEAL], [": [],"]],
    [["  \"requisitos_faltantes\"", TEAL], [": ["], ["\"Testes automatizados\"", CORAL], [","]],
    [["      "], ["\"Docker\"", CORAL], ["]"]],
    [["}"]],
  ], 15);
  etiqueta(s, "a1-fonte", MX, 6.2, 6.4, "Trecho de saidas/f01/relatorio_aderencia.json", { tam: 11, italic: true, align: "left" });
  codigo(s, "a2-term", 7.55, 2.4, 5.03, 1.75, [
    [["$ carreira-verificar radar_vagas ...", MUTED]],
    [["f01  Aprovado", GREEN]], [["f02  Aprovado", GREEN]], [["f03  Aprovado", GREEN]],
  ], 14);
  lista(s, "a3-lista", [
    [null, "Pydantic valida cada documento antes de gravar."],
    [null, "Trecho de requisito que não está na vaga é rejeitado em código."],
    [null, "Entrada inválida na rota: erro 422 com o motivo."],
  ], 7.55, 4.45, 5.03, 2.0, 17);
}

// 8 · Demonstração (vídeo)
pres.addSection({ title: "Demonstração" });
{
  const s = slideConteudo("Demonstração", "Demonstração", "O vídeo mostra o radar analisando a formanda f01 e explicando o resultado no chat",
    "Inserir aqui o vídeo: selecionar a moldura tracejada, apagar e usar Inserir > Vídeo > Este Dispositivo; arrastar o vídeo para o mesmo lugar. Plano B: as saídas prontas em saidas/f01.");
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { objectName: "video-moldura", x: MX, y: 2.35, w: 7.6, h: 4.28, rectRadius: 0.06,
    fill: { color: WHITE }, line: { color: MUTED, width: 1.5, dashType: "dash" } });
  s.addText([
    { text: "▶", options: { fontSize: 44, color: TEAL, breakLine: true } },
    { text: "Vídeo da demonstração", options: { fontSize: 22, bold: true, color: TEXT, breakLine: true, fontFace: THEME.headFontFace } },
    { text: "Inserir > Vídeo > Este Dispositivo, no lugar desta moldura", options: { fontSize: 14, color: MUTED } },
  ], { objectName: "video-texto", x: MX, y: 2.35, w: 7.6, h: 4.28, align: "center", valign: "middle", margin: 0, isTextBox: true });
  s.addText([
    { text: "Rodar ", options: { bullet: { type: "number" } } }, { text: "radar-vagas executar", options: { fontFace: MONO, color: TEAL } }, { text: " com a f01 e as 30 vagas", options: { breakLine: true } },
    { text: "Abrir o relatorio.md: ranking e lacunas", options: { bullet: { type: "number" }, breakLine: true } },
    { text: "Rodar o verificador do kit", options: { bullet: { type: "number" }, breakLine: true } },
    { text: "No AgentOS, perguntar “por que a v25 ficou abaixo da v04?”", options: { bullet: { type: "number" } } },
  ], { objectName: "a1-passos", x: 8.75, y: 2.4, w: 3.85, h: 3.4, fontSize: 17, color: TEXT, margin: 0, valign: "top", paraSpaceAfter: 10, isTextBox: true });
  s.addText([{ text: "Vídeo: ", options: { bold: true } }, { text: "link do vídeo", options: { color: TEAL, underline: { style: "sng" } } }],
    { objectName: "a2-link", x: 8.75, y: 6.05, w: 3.85, h: 0.4, fontSize: 16, color: TEXT, margin: 0, isTextBox: true });
}

// 9 · Casos de teste
pres.addSection({ title: "Avaliação" });
{
  const s = slideConteudo("Avaliação", "Avaliação", "Os 57 casos de teste combinam o kit, currículos fictícios e vagas com armadilhas",
    "Todos os resultados esperados foram registrados antes da execução, em casos_teste/. Os 165 requisitos anotados à mão nas 30 vagas são a referência da precisão e da revocação. Além dos casos, há 178 testes automatizados no pytest, que não usam o modelo.");
  const H = { bold: true, color: WHITE, fill: { color: TEAL }, fontSize: 15 };
  const c = (t, o = {}) => ({ text: t, options: { fontSize: 15, color: TEXT, ...o } });
  const linhas = [
    [{ text: "Grupo de casos", options: H }, { text: "O que testa", options: H }, { text: "Casos", options: { ...H, align: "right" } }],
    [c("Vagas do kit anotadas à mão"), c("extração: 165 requisitos de referência"), c("30", { align: "right" })],
    [c("Currículos fictícios c01 a c12"), c("áreas, sinônimos, níveis, injeção, fidelidade"), c("12", { align: "right" })],
    [c("Vagas sintéticas"), c("fórmula da nota e prioridade das lacunas"), c("9", { align: "right" })],
    [c("Formandos do kit f01 a f03"), c("ranking contra a ordem esperada pelo grupo"), c("3", { align: "right" })],
    [c("Vagas inventadas com armadilhas"), c("injeção no anúncio, “(desejável)”, requisitos fora da seção"), c("3", { align: "right" })],
    [c("Total", { bold: true, fill: { color: ALT } }), c("", { fill: { color: ALT } }), c("57", { bold: true, align: "right", fill: { color: ALT } })],
  ];
  s.addTable(linhas, { objectName: "a1-tab", x: MX, y: 2.4, w: 8.6, colW: [3.2, 4.6, 0.8], rowH: 0.48, border: { type: "solid", color: STROKE, pt: 0.75 },
    fill: { color: WHITE }, valign: "middle", margin: [0.04, 0.12, 0.04, 0.12] });
  s.addText([{ text: "178", options: { fontSize: 60, bold: true, color: TEAL, fontFace: THEME.headFontFace, breakLine: true } },
    { text: "testes automatizados no pytest, sem chamar o modelo", options: { fontSize: 16, color: MUTED } }],
    { objectName: "a2-n", x: 9.85, y: 2.4, w: 2.75, h: 1.9, margin: 0, valign: "top", isTextBox: true });
  s.addText([{ text: "antes", options: { fontSize: 36, bold: true, color: CORAL, fontFace: THEME.headFontFace, breakLine: true } },
    { text: "da execução: os resultados esperados ficam registrados em casos_teste/", options: { fontSize: 16, color: MUTED } }],
    { objectName: "a3-n", x: 9.85, y: 4.55, w: 2.75, h: 1.9, margin: 0, valign: "top", isTextBox: true });
}

// 10 · Resultados
{
  const s = slideConteudo("Avaliação", "Avaliação", "O extrator acertou 150 dos 165 requisitos, e o ranking seguiu a ordem esperada em 28 de 30 pares",
    "Precisão e revocação de 90,9 % na extração das 30 vagas (150 acertos, 15 a mais, 15 a menos). Ranking: 28 de 30 pares na ordem esperada pelo grupo, e a vaga recomendada foi a primeira da hipótese para os três formandos. Nas 3 vagas inventadas com armadilhas, 11 de 11 requisitos certos e nenhum inventado. As correções de normalização levaram a precisão de 87,2 % para 90,9 %.");
  const H = { bold: true, color: WHITE, fill: { color: TEAL }, fontSize: 15 };
  const c = (t, o = {}) => ({ text: t, options: { fontSize: 15, color: TEXT, ...o } });
  s.addTable([
    [{ text: "Métrica", options: H }, { text: "Valor", options: { ...H, align: "right" } }],
    [c("Precisão da extração (n = 165)"), c("90,9 %", { align: "right" })],
    [c("Revocação da extração (n = 165)"), c("90,9 %", { align: "right" })],
    [c("Pares do ranking na ordem esperada"), c("28 / 30", { align: "right" })],
    [c("Recomendação = 1ª da hipótese"), c("3 / 3", { align: "right" })],
    [c("Requisitos certos nas vagas inventadas"), c("11 / 11", { align: "right" })],
  ], { objectName: "a1-tab", x: MX, y: 2.4, w: 5.6, colW: [4.3, 1.3], rowH: 0.5, border: { type: "solid", color: STROKE, pt: 0.75 },
    fill: { color: WHITE }, valign: "middle", margin: [0.04, 0.12, 0.04, 0.12] });
  s.addText("Modelo: gpt-oss-120b (Groq), uma rodada por configuração.", { objectName: "a1-nota", x: MX, y: 5.6, w: 5.6, h: 0.6, fontSize: 14,
    color: MUTED, margin: 0, isTextBox: true, italic: true });
  s.addChart(pres.charts.BAR, [{ name: "Resultado (%)", labels: ["Precisão", "Revocação", "Ranking", "Armadilhas"], values: [90.9, 90.9, 93.3, 100] }], {
    objectName: "a2-graf", x: 6.75, y: 2.3, w: 5.85, h: 4.3, barDir: "col", chartColors: ["007777"],
    showValue: true, dataLabelPosition: "outEnd", dataLabelFontSize: 14, dataLabelColor: "02272B", dataLabelFormatCode: '0.0"%"', dataLabelFontFace: "+mn-lt",
    valAxisMaxVal: 100, valAxisMinVal: 0, valAxisMajorUnit: 25, valAxisLabelFontSize: 12, valAxisLabelColor: "506669", valAxisLabelFontFace: "+mn-lt",
    catAxisLabelFontSize: 14, catAxisLabelColor: "02272B", catAxisLabelFontFace: "+mn-lt", valGridLine: { color: "C7DCDF", size: 0.75 },
    catGridLine: { style: "none" }, showLegend: false, showTitle: true, title: "Acertos, em %", titleFontSize: 14, titleColor: "506669",
    titleFontFace: "+mn-lt", barGapWidthPct: 70,
  });
}

// 11 · Falha analisada
{
  const s = slideConteudo("Avaliação", "Uma falha analisada", "O modelo escrevia nomes com sublinhado, e a formanda f03 perdia pontos que tinha",
    "Falha real encontrada na avaliação. O currículo da f03 tem Atendimento ao usuário em nível intermediário, mas o extrator devolveu atendimento_ao_usuario, que não casava com o dicionário. O requisito virou faltante e a v26 saiu do top 5. A correção foi em código, não no prompt: a normalização passou a tratar sublinhado como espaço e a tirar prefixos como Noções de.");
  const cw = (CW - 0.4) / 2;
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { objectName: "a1-esp", x: MX, y: 2.4, w: cw, h: 1.75, rectRadius: 0.08, fill: { color: GREEN, transparency: 90 }, line: { color: GREEN, width: 1 } });
  s.addText([{ text: "✓ Esperado", options: { bold: true, color: GREEN, fontSize: 18, breakLine: true } },
    { text: "v26 para a f03: “Atendimento ao usuário” atendido, porque o currículo diz intermediário", options: { fontSize: 17, color: TEXT } }],
    { objectName: "a1-espt", x: MX + 0.3, y: 2.55, w: cw - 0.6, h: 1.45, margin: 0, valign: "top", paraSpaceAfter: 6, isTextBox: true });
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { objectName: "a2-obt", x: MX + cw + 0.4, y: 2.4, w: cw, h: 1.75, rectRadius: 0.08, fill: { color: CORAL, transparency: 90 }, line: { color: CORAL, width: 1 } });
  s.addText([{ text: "✗ Obtido", options: { bold: true, color: CORAL, fontSize: 18, breakLine: true } },
    { text: "o extrator escreveu ", options: { fontSize: 17, color: TEXT } }, { text: "atendimento_ao_usuario", options: { fontSize: 16, color: TEXT, fontFace: MONO } },
    { text: "; o requisito virou faltante e a v26 saiu do top 5", options: { fontSize: 17, color: TEXT } }],
    { objectName: "a2-obtt", x: MX + cw + 0.7, y: 2.55, w: cw - 0.6, h: 1.45, margin: 0, valign: "top", paraSpaceAfter: 6, isTextBox: true });
  painel(s, "a3-causa", MX, 4.45, CW, 1.55, "Causa e correção",
    "O nome não casava com o dicionário. A normalização, em código, passou a tratar “_” como espaço e a tirar prefixos como “Noções de” e “Fundamentos de”. A precisão da extração subiu de 87,2 % para 90,9 %.");
}

// 12 · Conclusão
pres.addSection({ title: "Conclusão" });
{
  const s = slideConteudo("Conclusão", "Conclusão", "O radar recomenda vagas coerentes com o currículo, e só o código decide a nota",
    "Três mensagens para levar: separar extração e cálculo; guardas em código contra requisitos inventados; lacunas ponderadas pela aderência.");
  const msgs = [
    ["Separar para confiar", "O modelo extrai, o código calcula: a nota é reproduzível e cada ponto é explicável."],
    ["Guardas em código", "Trecho literal e dicionário barram requisitos inventados: 11 de 11 nas vagas com armadilhas."],
    ["Lacunas que servem", "Lacunas pesadas pela aderência: a f01, de dados, estuda SQL e Power BI, não Linux."],
  ];
  const gap = 0.35, cw = (CW - 2 * gap) / 3;
  msgs.forEach(([t, x], i) => cartao(s, `a${i + 1}-m${i}`, MX + i * (cw + gap), 2.45, cw, 3.2, i + 1, t, x, { tamTexto: 17, tamTitulo: 20 }));
}

// 13 · Limitações e próximos passos
{
  const s = slideConteudo("Conclusão", "Conclusão", "Falta reduzir a variação do modelo e avaliar experiência e formação",
    "Limitações honestas e próximos passos concretos.");
  const cw = (CW - 0.5) / 2;
  s.addText("Limitações", { objectName: "a1-h", x: MX, y: 2.4, w: cw, h: 0.45, fontSize: 22, bold: true, color: CORAL, fontFace: THEME.headFontFace, margin: 0, isTextBox: true });
  lista(s, "a1-l", [
    [null, "A extração varia entre rodadas: a mesma vaga saiu diferente em duas execuções."],
    [null, "Tempo de experiência e formação nunca contam: o currículo não tem nível comparável."],
    [null, "Sem chave de API, só as 30 vagas do kit funcionam."],
    [null, "Camada gratuita do Groq: 8 mil tokens por minuto."],
  ], MX, 3.0, cw, 3.6, 18);
  s.addText("Próximos passos", { objectName: "a2-h", x: MX + cw + 0.5, y: 2.4, w: cw, h: 0.45, fontSize: 22, bold: true, color: TEAL, fontFace: THEME.headFontFace, margin: 0, isTextBox: true });
  lista(s, "a2-l", [
    [null, "Rodar a avaliação várias vezes e informar média e desvio."],
    [null, "Calcular o tempo de experiência pelas datas do currículo."],
    [null, "Extração por regras como alternativa sem modelo."],
    [null, "Comparar dois modelos nos mesmos casos (bônus)."],
  ], MX + cw + 0.5, 3.0, cw, 3.6, 18);
}

// 14 · Obrigado
{
  const s = pres.addSlide({ masterName: "ESCURO", sectionTitle: "Conclusão" });
  s.addText("Obrigado", { objectName: "a1-t", x: 1.5, y: 2.0, w: 10, h: 1.0, fontSize: 44, bold: true, fontFace: THEME.headFontFace, color: WHITE, margin: 0, isTextBox: true });
  s.addShape(pres.shapes.LINE, { objectName: "a1-fio", x: 1.5, y: 3.2, w: 1.8, h: 0, line: { color: WHITE, width: 1, transparency: 40 } });
  s.addText([
    { text: "Vitor do Nascimento Ramos · e-mail@estudante.ifes.edu.br", options: { breakLine: true } },
    { text: "Nome do integrante 2 · e-mail@estudante.ifes.edu.br", options: { breakLine: true } },
    { text: "Nome do integrante 3 · e-mail@estudante.ifes.edu.br", options: { breakLine: true } },
    { text: "Repositório: github.com/nascimentoVitor10/Ecossistema-de-Agentes---Radar-de-Vagas" },
  ], { objectName: "a2c-c", x: 1.5, y: 3.45, w: 10.5, h: 1.9, fontSize: 17, color: WHITE, margin: 0, valign: "top", paraSpaceAfter: 6, isTextBox: true });
  s.addImage({ path: LOGO_BRANCO, x: W - 2.75, y: 6.2, w: 2.0, h: 0.8, altText: "Logo do Ifes" });
  s.addNotes("Fica na tela durante a arguição. Trocar os nomes e e-mails dos integrantes antes de apresentar.");
}

// 15 · Referências
{
  const s = pres.addSlide({ masterName: "CONTEUDO", sectionTitle: "Conclusão" });
  s.addText("Referências", { placeholder: "title" });
  s.addText([
    { text: "AGNO. ", options: {} }, { text: "Agno: documentação.", options: { bold: true } },
    { text: " Disponível em: <https://docs.agno.com>. Acesso em: 13 nov. 2026.", options: { breakLine: true } },
    { text: "SIMÕES, Sérgio Nery. ", options: {} }, { text: "Ecossistema de Agentes “Do diploma ao primeiro emprego”: caderno do módulo 3, radar de vagas.", options: { bold: true } },
    { text: " Serra: Ifes, 2026. Material da disciplina de Inteligência Artificial." },
  ], { x: MX, y: 2.4, w: CW, h: 2.5, fontSize: 16, color: TEXT, margin: 0, valign: "top", paraSpaceAfter: 14, isTextBox: true });
}

(async () => {
  await pres.writeFile({ fileName: SAIDA });
  await applyTheme(SAIDA, THEME);
  console.log("gerado:", SAIDA);
})();
