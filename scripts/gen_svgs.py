"""Gera os SVGs animados do perfil (assets/). Rode: python scripts/gen_svgs.py

Uma linguagem só para o perfil inteiro: painel escuro com dois cantos chanfrados, linha neon,
texto monoespaçado. Os painéis são escuros nos dois temas do GitHub, como telas de terminal.
"""
import random
import re
from pathlib import Path
from xml.sax.saxutils import escape

ASSETS = Path(__file__).resolve().parent.parent / "assets"
FONT_MONO = "ui-monospace,SFMono-Regular,'SF Mono',Menlo,Consolas,'Liberation Mono',monospace"
FONT_SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI','Noto Sans',Helvetica,Arial,sans-serif"

VERDE, VERDE_CLARO, SUAVE, APAGADO = "#00ff41", "#d7ffe0", "#6fbf7f", "#3f6f4a"
CIANO, ALERTA, PRETO, PAINEL = "#22d3ee", "#ff2a6d", "#020604", "#07130b"

FONT_CHUVA = "'MS Gothic','Hiragino Kaku Gothic ProN','Noto Sans Mono CJK JP',ui-monospace,monospace"
CARACTERES = "ｱｲｳｴｵｶｷｸｹｺｻｼｽｾｿﾀﾁﾂﾃﾄﾅﾆﾇﾈﾉﾊﾋﾌﾍﾎﾏﾐﾑﾒﾓﾔﾕﾖﾗﾘﾙﾚﾛﾜﾝ0123456789Z:・.=*+<>|"
BRILHO = ('<filter id="brilho" x="-20%" y="-50%" width="140%" height="200%"><feGaussianBlur stdDeviation="3" result="b"/>'
          '<feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>')
BRILHO_FINO = ('<filter id="fino" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="1.6" result="b"/>'
               '<feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>')
GRADE = (f'<pattern id="grade" width="24" height="24" patternUnits="userSpaceOnUse">'
         f'<path d="M24 0H0V24" fill="none" stroke="{VERDE}" stroke-opacity=".06"/></pattern>')
VARRE = (f'<linearGradient id="varre" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{VERDE}" stop-opacity="0"/>'
         f'<stop offset="1" stop-color="{VERDE}" stop-opacity=".12"/></linearGradient>')


def salvar(nome, conteudo):
    ASSETS.joinpath(nome).parent.mkdir(parents=True, exist_ok=True)
    ASSETS.joinpath(nome).write_text(conteudo, encoding="utf-8", newline="\n")


# ---------------------------------------------------------------- peças comuns

def chanfro(w, h, c=14, m=1.0):
    """Contorno do painel: cantos superior esquerdo e inferior direito cortados."""
    return f"M{m + c} {m} H{w - m} V{h - m - c} L{w - m - c} {h - m} H{m} V{m + c} Z"


def moldura(w, h, c=14, braco=18):
    """Linha fina no contorno e reforço neon nos dois cantos cortados."""
    return (f'<path d="{chanfro(w, h, c)}" fill="none" stroke="{VERDE}" stroke-opacity=".35"/>'
            f'<path d="M1 {c + braco} V{c + 1} L{c + 1} 1 H{c + braco} M{w - 1} {h - c - braco} V{h - c - 1} '
            f'L{w - c - 1} {h - 1} H{w - c - braco}" fill="none" stroke="{VERDE}" stroke-width="2"/>')


def fundo(w, h, miolo=""):
    """Fundo preto com grade, recortado no formato do painel. miolo = camadas extras (chuva, varredura)."""
    return (f'<g clip-path="url(#recorte)"><rect width="{w}" height="{h}" fill="{PRETO}"/>'
            f'<rect width="{w}" height="{h}" fill="url(#grade)"/>{miolo}</g>')


def recorte(w, h, c=14):
    return f'<clipPath id="recorte"><path d="{chanfro(w, h, c)}"/></clipPath>'


def varredura(w, h, dur=6):
    return (f'<rect width="{w}" height="36" fill="url(#varre)"><animateTransform attributeName="transform" '
            f'type="translate" from="0 -36" to="0 {h}" dur="{dur}s" repeatCount="indefinite"/></rect>')


def cursor():
    return ('<tspan><animate attributeName="fill-opacity" values="1;1;0;0" keyTimes="0;.5;.5;1" dur="1s" '
            'repeatCount="indefinite"/> █</tspan>')


def chuva(largura, altura, semente, passo=18, opacidade=1.0):
    """Colunas de caracteres caindo, cada uma com velocidade e atraso próprios."""
    rnd = random.Random(semente)
    colunas = []
    for x in range(6, largura, passo):
        n = rnd.randint(7, 20)
        chars = "".join(
            f'<tspan x="{x}" y="{i * 17}" fill="{VERDE_CLARO if i == n - 1 else VERDE}" '
            f'fill-opacity="{1 if i == n - 1 else round((i + 1) / n * .8, 2)}">{escape(rnd.choice(CARACTERES))}</tspan>'
            for i in range(n))
        dur = rnd.uniform(4, 10)
        colunas.append(
            f'<text>{chars}<animateTransform attributeName="transform" type="translate" '
            f'from="0 {-n * 17}" to="0 {altura + 20}" dur="{dur:.1f}s" begin="-{rnd.uniform(0, dur):.1f}s" '
            f'repeatCount="indefinite"/></text>')
    return f'<g font-family="{FONT_CHUVA}" font-size="15" opacity="{opacidade}">{"".join(colunas)}</g>'


def logo(nome, x, y, tam):
    """Logo vetorial embutido (o GitHub bloqueia imagem em data: dentro de SVG)."""
    svg = (ASSETS / "logos" / f"{nome}.svg").read_text(encoding="utf-8")
    viewbox = re.search(r'viewBox="([^"]+)"', svg).group(1)
    miolo = svg[svg.index(">") + 1:svg.rindex("</svg>")]
    return f'<svg x="{x}" y="{y}" width="{tam}" height="{tam}" viewBox="{viewbox}">{miolo}</svg>'


def quebrar(texto, largura):
    linhas, atual = [], ""
    for p in texto.split():
        if len(atual) + len(p) + 1 > largura and atual:
            linhas.append(atual)
            atual = p
        else:
            atual = f"{atual} {p}".strip()
    return linhas + [atual]


# ---------------------------------------------------------------- cabeçalho

def cabecalho():
    W, H, C = 900, 260, 20

    def entra(atraso, conteudo):
        # Sem animação o texto já aparece (opacidade base 1); com animação, entra subindo.
        dur, k = atraso + .7, atraso / (atraso + .7)
        return (f'<g><animate attributeName="opacity" values="0;0;1" keyTimes="0;{k:.3f};1" dur="{dur:.2f}s" fill="freeze"/>'
                f'<animateTransform attributeName="transform" type="translate" values="0 12;0 12;0 0" '
                f'keyTimes="0;{k:.3f};1" dur="{dur:.2f}s" fill="freeze" calcMode="spline" '
                f'keySplines="0 0 1 1;.2 .8 .2 1"/>{conteudo}</g>')

    nome = '<text x="46" y="126" font-size="50" font-weight="800" letter-spacing="-1"{extra}>Douglas Henrique</text>'
    # glitch: a cada 6s duas cópias deslocadas piscam por um instante
    glitch = "".join(
        f'<g opacity="0" fill="{cor}"><animate attributeName="opacity" values="0;0;.8;0;.6;0" '
        f'keyTimes="0;.9;.91;.93;.95;1" dur="6s" repeatCount="indefinite"/>'
        f'{nome.format(extra=f" transform=\"translate({dx} 0)\"")}</g>'
        for cor, dx in ((ALERTA, -3), ("#05d9e8", 3)))

    numeros = [("3", "produtos no ar"), ("2FA · Argon2 · LGPD", "segurança por padrão"), ("TS · Py · Java", "no dia a dia")]
    stats, x = "", 48
    for i, (n, rotulo) in enumerate(numeros):
        stats += entra(.9 + i * .15, f'<text x="{x}" y="212" font-size="22" font-weight="800" fill="{VERDE_CLARO}">{n}</text>'
                                     f'<text x="{x}" y="232" font-size="12" fill="{SUAVE}" font-family="{FONT_MONO}">{rotulo}</text>')
        x += 46 + max(len(n) * 13, len(rotulo) * 7.4)
        if i < len(numeros) - 1:
            stats += entra(.9 + i * .15, f'<rect x="{x - 22}" y="194" width="1" height="40" fill="{VERDE}" opacity=".3"/>')

    pos = {"simulai": (650, 34, "SimulAI Academy"), "datalock": (780, 88, "DataLock"), "dividiu": (668, 150, "Dividiu")}
    centro = {k: (x + 35, y + 35) for k, (x, y, _) in pos.items()}
    (ax, ay), (bx, by), (cx, cy) = centro["simulai"], centro["datalock"], centro["dividiu"]
    trilho = f"M{ax} {ay} L{bx} {by} L{cx} {cy} Z"
    tiles = ""
    for i, (nome_logo, (x, y, rotulo)) in enumerate(pos.items()):
        tiles += (f'<g><animateTransform attributeName="transform" type="translate" values="0 0;0 -6;0 0" '
                  f'dur="4.5s" begin="-{i * 1.5}s" repeatCount="indefinite" calcMode="spline" '
                  f'keyTimes="0;.5;1" keySplines=".45 0 .55 1;.45 0 .55 1"/>'
                  f'<path d="M{x + 10} {y} H{x + 70} V{y + 60} L{x + 60} {y + 70} H{x} V{y + 10} Z" fill="{PAINEL}" stroke="{VERDE}" stroke-opacity=".55"/>'
                  f'{logo(nome_logo, x + 9, y + 9, 52)}'
                  f'<text x="{x + 35}" y="{y + 88}" text-anchor="middle" font-size="11" font-family="{FONT_MONO}" fill="{SUAVE}">{rotulo}</text></g>')

    camadas = chuva(W, H, 7) + f'<rect width="{W}" height="{H}" fill="url(#veu)"/>' + varredura(W, H, 5)
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="Douglas Henrique, dev full stack e segurança de dados">
<defs>{BRILHO}{GRADE}{VARRE}{recorte(W, H, C)}
<linearGradient id="veu" x1="0" x2="1"><stop offset="0" stop-color="{PRETO}" stop-opacity=".92"/><stop offset=".55" stop-color="{PRETO}" stop-opacity=".7"/><stop offset="1" stop-color="{PRETO}" stop-opacity=".25"/></linearGradient>
</defs>
{fundo(W, H, camadas)}
{moldura(W, H, C, 26)}
<g font-family="{FONT_SANS}">
{entra(.1, f'<text x="48" y="68" font-size="13" font-weight="700" letter-spacing="2" fill="{VERDE}" font-family="{FONT_MONO}">[ DEV FULL STACK · SEGURANÇA DE DADOS ]</text>')}
{entra(.3, f'{glitch}<g fill="{VERDE}" filter="url(#brilho)">{nome.format(extra="")}</g>')}
{entra(.55, f'<text x="48" y="162" font-size="16" fill="#b7f5c4" font-family="{FONT_MONO}">Crio produtos com IA, protejo dados e automatizo processos.</text>')}
{stats}
<path d="{trilho}" fill="none" stroke="{VERDE}" stroke-opacity=".5" stroke-width="1.5" stroke-dasharray="4 6">
<animate attributeName="stroke-dashoffset" from="0" to="-40" dur="2s" repeatCount="indefinite"/></path>
<circle r="4" fill="{VERDE}" filter="url(#brilho)"><animateMotion dur="7s" repeatCount="indefinite" path="{trilho}"/></circle>
{tiles}
</g></svg>'''
    salvar("cabecalho.svg", svg)


# ---------------------------------------------------------------- faixas de seção

SECOES = [
    ("quem", "00", "Quem está aí?", "who's there"),
    ("produtos", "01", "Produtos que construí", "products"),
    ("seguranca", "02", "Segurança de dados", "data security"),
    ("open-source", "03", "Open source", "plugins · Camunda Modeler"),
    ("fluxo", "04", "Como eu trabalho", "em BPMN, claro"),
    ("jogo", "05", "Jogue comigo", "jogo da velha vs. bot"),
    ("stack", "06", "Stack", "ferramentas"),
    ("atividade", "07", "Atividade", "github activity"),
]


def secao(nome, numero, titulo, nota):
    W, H, C = 900, 44, 10
    texto = titulo.upper()
    fim_titulo = 64 + len(texto) * 12.2
    ini_nota = 880 - (len(nota) + 3) * 6.7
    x1, x2 = fim_titulo + 14, ini_nota - 14
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{escape(titulo)}">
<defs>{GRADE}{recorte(W, H, C)}</defs>
{fundo(W, H)}
{moldura(W, H, C, 12)}
<path d="M22 10 H50 V28 L44 34 H16 V16 Z" fill="{VERDE}"/>
<g font-family="{FONT_MONO}">
<text x="33" y="27" text-anchor="middle" font-size="13" font-weight="700" fill="{PRETO}">{numero}</text>
<text x="64" y="28" font-size="16" font-weight="700" letter-spacing="2.5" fill="{VERDE_CLARO}">{escape(texto)}</text>
<text x="880" y="26" text-anchor="end" font-size="11" fill="{SUAVE}">// {escape(nota)}</text>
</g>
<path d="M{x1:.0f} 22 H{x2:.0f}" stroke="{VERDE}" stroke-opacity=".25"/>
<rect x="{x1:.0f}" y="21" width="46" height="2" fill="{VERDE}"><animate attributeName="x" values="{x1:.0f};{x2 - 46:.0f};{x1:.0f}" dur="7s" repeatCount="indefinite"/><animate attributeName="opacity" values=".2;1;.2" dur="3.5s" repeatCount="indefinite"/></rect>
</svg>'''
    salvar(f"secoes/{nome}.svg", svg)


# ---------------------------------------------------------------- segurança

def seguranca():
    W, H, C = 900, 250, 18
    itens = [
        ("senhas com hash Argon2 / bcrypt", "nunca texto puro"),
        ("login com 2FA + JWT", "token assinado"),
        ("monitoramento de vazamentos", "breaches e paste sites"),
        ("cofre de senhas", "com histórico de renovação"),
        ("varredura de arquivos enviados", "antes de entrar no sistema"),
        ("helmet · rate limit · Zod · DOMPurify", "contra injeção e abuso"),
        ("LGPD", "adequação de empresas à lei"),
    ]
    T, x0, y0, lh = 14.0, 290, 74, 22
    linhas = []
    for i, (oque, nota) in enumerate(itens):
        t = .6 + i * .55
        linhas.append(
            f'<g><animate attributeName="opacity" values="0;1;1" keyTimes="0;{t / T:.3f};1" dur="{T}s" '
            f'repeatCount="indefinite" calcMode="discrete"/>'
            f'<text x="{x0}" y="{y0 + i * lh}"><tspan fill="{VERDE}" font-weight="700">[ OK ]</tspan>'
            f'<tspan fill="{VERDE_CLARO}" dx="10">{escape(oque)}</tspan><tspan fill="#5f9e6c" dx="10">// {escape(nota)}</tspan></text></g>')
    t_fim = .6 + len(itens) * .55
    status = (f'<g><animate attributeName="opacity" values="0;1;1" keyTimes="0;{t_fim / T:.3f};1" dur="{T}s" '
              f'repeatCount="indefinite" calcMode="discrete"/>'
              f'<text x="{x0}" y="{y0 + len(itens) * lh + 14}" fill="{VERDE}" font-weight="700" filter="url(#brilho)">&gt; {len(itens)} controles em produção · achou falha? SECURITY.md'
              f'{cursor()}</text></g>')

    escudo = "M150 40 L222 66 V122 C222 166 192 196 150 214 C108 196 78 166 78 122 V66 Z"
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="Checklist de segurança de dados">
<defs>{BRILHO}{GRADE}{recorte(W, H, C)}
<clipPath id="escudo"><path d="{escudo}"/></clipPath>
<linearGradient id="feixe" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{VERDE}" stop-opacity="0"/><stop offset="1" stop-color="{VERDE}" stop-opacity=".55"/></linearGradient></defs>
{fundo(W, H, chuva(W, H, 21, 22, .16))}
{moldura(W, H, C, 24)}
<circle cx="150" cy="127" r="80" fill="none" stroke="{VERDE}" stroke-width="1.5"><animate attributeName="r" values="80;112" dur="2.4s" repeatCount="indefinite"/><animate attributeName="stroke-opacity" values=".6;0" dur="2.4s" repeatCount="indefinite"/></circle>
<path d="{escudo}" fill="{PAINEL}" stroke="{VERDE}" stroke-width="2.5" filter="url(#brilho)"/>
<g clip-path="url(#escudo)"><rect x="70" y="0" width="160" height="34" fill="url(#feixe)"><animateTransform attributeName="transform" type="translate" values="0 6;0 190;0 6" dur="3s" repeatCount="indefinite"/></rect></g>
<rect x="126" y="118" width="48" height="40" rx="6" fill="{VERDE}"/>
<path d="M135 118 V106 A15 15 0 0 1 165 106 V118" fill="none" stroke="{VERDE}" stroke-width="6"/>
<circle cx="150" cy="134" r="5" fill="{PRETO}"/><rect x="148" y="136" width="4" height="12" rx="2" fill="{PRETO}"/>
<g font-family="{FONT_MONO}" font-size="14">
<text x="{x0}" y="42" fill="{SUAVE}">$ ./auditoria --produtos simulai,datalock,dividiu</text>
{"".join(linhas)}{status}
</g></svg>'''
    salvar("seguranca.svg", svg)


# ---------------------------------------------------------------- fluxo BPMN

def fluxo():
    """O caminho que o histórico no GitHub mostra: branch feat/fix, PR com título FEAT/FIX,
    portões de CI (testes, integração, navegador, migração de banco), revisão e deploy automático."""
    W, H, C = 900, 250, 18
    Y = 122  # linha principal

    def no(x, w, titulo, nota):
        y, h = Y - 28, 56
        return (f'<path d="M{x + 8} {y} H{x + w} V{y + h - 8} L{x + w - 8} {y + h} H{x} V{y + 8} Z" fill="{PAINEL}" stroke="{VERDE}" stroke-opacity=".7" stroke-width="1.3"/>'
                f'<text x="{x + w / 2}" y="{Y - 3}" text-anchor="middle" font-size="12" font-weight="700" fill="{VERDE_CLARO}" letter-spacing=".8">{escape(titulo)}</text>'
                f'<text x="{x + w / 2}" y="{Y + 14}" text-anchor="middle" font-size="11" fill="{SUAVE}">{escape(nota)}</text>')

    seta = f'stroke="{VERDE}" stroke-opacity=".6" stroke-width="1.4" fill="none" marker-end="url(#seta)"'
    setas = [f"M41 {Y} H54", f"M156 {Y} H170", f"M272 {Y} H286", f"M388 {Y} H402", f"M504 {Y} H518",
             f"M568 {Y} H602", f"M704 {Y} H718", f"M836 {Y} H851"]
    volta = f"M544 {Y + 24} V198 H338 V{Y + 32}"
    caminho_a = f"M28 {Y} H866"
    caminho_b = f"M28 {Y} H544 V198 H338 V{Y} H866"  # CI vermelho: volta, corrige e passa de novo

    def token(caminho, primeiro):
        op = "1;0" if primeiro else "0;1"
        return (f'<g><animate attributeName="opacity" dur="24s" repeatCount="indefinite" calcMode="discrete" keyTimes="0;.5" values="{op}"/>'
                f'<circle r="12" fill="{VERDE}" opacity=".22"><animate attributeName="r" values="8;14;8" dur="1.2s" repeatCount="indefinite"/></circle>'
                f'<circle r="5.5" fill="{VERDE_CLARO}" filter="url(#fino)"/>'
                f'<animateMotion dur="12s" repeatCount="indefinite" path="{caminho}" calcMode="linear"/></g>')

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="Fluxo BPMN de como eu trabalho">
<defs>{BRILHO_FINO}{GRADE}{VARRE}{recorte(W, H, C)}
<marker id="seta" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0 L10 5 L0 10 z" fill="{VERDE}" fill-opacity=".8"/></marker>
<marker id="seta-volta" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0 L10 5 L0 10 z" fill="{ALERTA}"/></marker></defs>
{fundo(W, H, varredura(W, H, 8))}
{moldura(W, H, C, 24)}
<g font-family="{FONT_MONO}">
<text x="26" y="40" font-size="13" fill="{SUAVE}">$ fluxo --real<tspan fill="{APAGADO}">   # tirado do meu histórico no GitHub, não de um manual</tspan></text>
<text x="874" y="40" text-anchor="end" font-size="12" font-weight="700" fill="{VERDE}">150 PRs · 120+ revisões</text>
<circle cx="28" cy="{Y}" r="13" fill="{PAINEL}" stroke="{VERDE}" stroke-width="1.4"/>
<text x="28" y="{Y + 34}" text-anchor="middle" font-size="10.5" fill="{SUAVE}">demanda</text>
{no(56, 100, "ENTENDER", "o processo")}
<text x="106" y="{Y + 46}" text-anchor="middle" font-size="10.5" font-weight="700" fill="{CIANO}" letter-spacing=".6">BPMN · DMN</text>
{no(172, 100, "BRANCH", "feat/ · fix/")}
{no(288, 100, "CÓDIGO", "+ testes")}
{no(404, 100, "PULL REQUEST", "FEAT · FIX")}
<path d="M544 {Y - 24} L568 {Y} L544 {Y + 24} L520 {Y} Z" fill="{PAINEL}" stroke="{CIANO}" stroke-width="1.4"/>
<text x="544" y="{Y + 5}" text-anchor="middle" font-size="15" font-weight="700" fill="{CIANO}">×</text>
<text x="544" y="{Y - 34}" text-anchor="middle" font-size="11" font-weight="700" fill="{CIANO}" letter-spacing=".6">CI VERDE?</text>
<text x="574" y="{Y - 8}" font-size="10.5" fill="{VERDE}">sim</text>
<text x="552" y="{Y + 46}" font-size="10.5" fill="{ALERTA}">não: corrige</text>
{no(604, 100, "REVISÃO", "de código")}
{no(720, 116, "MERGE", "deploy automático")}
<circle cx="866" cy="{Y}" r="13" fill="{PAINEL}" stroke="{VERDE_CLARO}" stroke-width="3.5"/>
<text x="866" y="{Y + 34}" text-anchor="middle" font-size="10.5" fill="{SUAVE}">produção</text>
{"".join(f'<path d="{d}" {seta}/>' for d in setas)}
<path d="{volta}" fill="none" stroke="{ALERTA}" stroke-opacity=".8" stroke-width="1.3" stroke-dasharray="5 5" marker-end="url(#seta-volta)"><animate attributeName="stroke-dashoffset" from="0" to="-20" dur="1.2s" repeatCount="indefinite"/></path>
<text x="441" y="224" text-anchor="middle" font-size="11" fill="{SUAVE}">portões do CI: <tspan fill="{CIANO}" font-weight="700">testes · integração · navegador · migração de banco</tspan></text>
{token(caminho_a, True)}{token(caminho_b, False)}
</g></svg>'''
    salvar("fluxo.svg", svg)


# ---------------------------------------------------------------- cards

GLIFOS = {
    "re-xlsx": "M29 31h20v16h-20z M29 36.4h20 M29 41.7h20 M36 31v16",  # planilha
    "re-lint": "M29 40l7 7 13-15",  # visto
    "re-docs": "M30 32h18 M30 39h18 M30 46h11",  # linhas de texto
}


def icone(nome, titulo):
    base = f'<path d="M26 20 H58 V52 L52 58 H20 V26 Z" fill="{PAINEL}" stroke="{VERDE}" stroke-opacity=".55"/>'
    if (ASSETS / "logos" / f"{nome}.svg").exists():
        return base + logo(nome, 24, 24, 30)
    if nome in GLIFOS:
        return base + (f'<path d="{GLIFOS[nome]}" fill="none" stroke="{VERDE}" stroke-width="2.4" '
                       f'stroke-linecap="round" stroke-linejoin="round" filter="url(#fino)"/>')
    return base + f'<text x="39" y="46" text-anchor="middle" font-size="19" font-weight="800" fill="{VERDE}">{escape(titulo[0])}</text>'


def card(nome, codigo, titulo, tag, descricao, estado, rodape):
    W, H, C = 300, 170, 12
    linhas = quebrar(descricao, 38)
    desc = "".join(f'<text x="20" y="{90 + i * 17}" font-size="12.5" fill="#a9d9b4">{escape(l)}</text>'
                   for i, l in enumerate(linhas[:3]))
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{escape(titulo)}">
<defs>{BRILHO_FINO}{GRADE}{VARRE}{recorte(W, H, C)}</defs>
{fundo(W, H, varredura(W, H, 6))}
{moldura(W, H, C, 14)}
<g font-family="{FONT_SANS}">
{icone(nome, titulo)}
<text x="70" y="38" font-size="17" font-weight="700" fill="{VERDE_CLARO}">{escape(titulo)}</text>
<text x="70" y="55" font-size="10" font-weight="700" fill="{CIANO}" letter-spacing="1" font-family="{FONT_MONO}">{escape(tag.upper())}</text>
<text x="282" y="26" text-anchor="end" font-size="10" fill="{APAGADO}" font-family="{FONT_MONO}">{codigo}</text>
{desc}
<path d="M20 136 H280" stroke="{VERDE}" stroke-opacity=".18"/>
<circle cx="24" cy="151" r="3.5" fill="{VERDE}"><animate attributeName="opacity" values="1;.25;1" dur="2s" repeatCount="indefinite"/></circle>
<text x="34" y="155" font-size="10.5" font-weight="700" font-family="{FONT_MONO}" fill="{VERDE}" letter-spacing=".8">{estado}</text>
<text x="280" y="155" text-anchor="end" font-size="11" font-family="{FONT_MONO}" fill="{SUAVE}">{escape(rodape)} ↗</text>
</g></svg>'''
    salvar(f"cards/{nome}.svg", svg)


CARDS = [
    ("simulai", "PRD-01", "SimulAI Academy", "Edtech · IA",
     "Estude com IA, não contra ela. Seu PDF vira simulado, mapa mental e redação corrigida no padrão ENEM.",
     "ONLINE", "simulaiacademy.com"),
    ("datalock", "PRD-02", "DataLock", "Cibersegurança · LGPD",
     "Proteção avançada de dados e adequação à LGPD para empresas.",
     "ONLINE", "datalock.com.br"),
    ("dividiu", "PRD-03", "Dividiu", "App · Pix",
     "Juntou a galera, dividiu a conta. Rateio automático, comprovante e cobrança no Pix.",
     "ONLINE", "dividiu.app"),
    ("re-xlsx", "OSS-01", "re-xlsx", "Plugin Camunda Modeler",
     "Excel ⇄ tabelas de decisão DMN, com tipos FEEL e hit policy configurável.",
     "OPEN SOURCE", "github"),
    ("re-lint", "OSS-02", "re-lint", "Plugin Camunda Modeler",
     "Valida convenções do BPMN e marca os problemas direto no diagrama.",
     "OPEN SOURCE", "github"),
    ("re-docs", "OSS-03", "re-docs", "Plugin Camunda Modeler",
     "Documentação do processo com busca e exportação em HTML, Markdown, PNG e SVG.",
     "OPEN SOURCE", "github"),
]


# ---------------------------------------------------------------- stack

STACK = [
    ("front", ["TypeScript", "JavaScript", "React", "Vite", "Tailwind", "HTML", "CSS"]),
    ("back", ["Node.js", "Express", "Fastify", "Prisma", "Zod", "Python", "Java", "MySQL"]),
    ("infra", ["Git", "GitHub Actions", "Docker", "Vitest", "Camunda", "Postman"]),
]
DIA_A_DIA = {"TypeScript", "React", "Node.js", "Prisma", "Camunda"}


def stack():
    W, H, C = 900, 184, 18
    linhas, n = "", 0
    for i, (grupo, itens) in enumerate(STACK):
        y = 62 + i * 38
        linhas += f'<text x="26" y="{y + 17}" font-size="12" fill="{SUAVE}">{grupo}/</text>'
        x = 92
        for item in itens:
            w = round(len(item) * 7.3 + 22)
            forte = item in DIA_A_DIA
            dur = 1 + n * .07
            linhas += (
                f'<g><animate attributeName="opacity" values="0;0;1" keyTimes="0;{(dur - .4) / dur:.3f};1" dur="{dur:.2f}s" fill="freeze"/>'
                f'<path d="M{x + 5} {y} H{x + w} V{y + 21} L{x + w - 5} {y + 26} H{x} V{y + 5} Z" '
                f'fill="{VERDE if forte else PAINEL}" stroke="{VERDE}" stroke-opacity="{1 if forte else .5}"/>'
                f'<text x="{x + w / 2}" y="{y + 17.5}" text-anchor="middle" font-size="12" '
                f'font-weight="{700 if forte else 400}" fill="{PRETO if forte else VERDE_CLARO}">{escape(item)}</text></g>')
            x += w + 8
            n += 1
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="Stack">
<defs>{GRADE}{VARRE}{recorte(W, H, C)}</defs>
{fundo(W, H, varredura(W, H, 7))}
{moldura(W, H, C, 24)}
<g font-family="{FONT_MONO}">
<text x="26" y="40" font-size="13" fill="{SUAVE}">$ stack --list{cursor()}</text>
<path d="M770 28 H784 V37 L780 41 H766 V32 Z" fill="{VERDE}"/>
<text x="874" y="39" text-anchor="end" font-size="11" fill="{SUAVE}">no dia a dia</text>
{linhas}
</g></svg>'''
    salvar("stack.svg", svg)


# ---------------------------------------------------------------- jogo da velha

def pecas():
    def peca(miolo):
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 80 80" width="80" height="80"><defs>{BRILHO_FINO}</defs>'
                f'<path d="M12 3 H77 V68 L68 77 H3 V12 Z" fill="{PRETO}" stroke="{VERDE}" stroke-opacity=".4" stroke-width="1.5"/>'
                f'<path d="M3 26 V12 L12 3 H26 M77 54 V68 L68 77 H54" fill="none" stroke="{VERDE}" stroke-width="2"/>'
                f'{miolo}</svg>')

    salvar("velha/x.svg", peca(f'<path d="M27 27 L53 53 M53 27 L27 53" stroke="{VERDE}" stroke-width="7" stroke-linecap="round" filter="url(#fino)"/>'))
    salvar("velha/o.svg", peca(f'<circle cx="40" cy="40" r="15" fill="none" stroke="{CIANO}" stroke-width="7" filter="url(#fino)"/>'))
    salvar("velha/vazio.svg", peca(
        f'<circle cx="40" cy="40" r="15" fill="none" stroke="{VERDE}" stroke-opacity=".25" stroke-dasharray="3 5">'
        f'<animateTransform attributeName="transform" type="rotate" from="0 40 40" to="360 40 40" dur="12s" repeatCount="indefinite"/></circle>'
        f'<path d="M40 33 V47 M33 40 H47" stroke="{VERDE}" stroke-width="2.5" stroke-linecap="round">'
        f'<animate attributeName="stroke-opacity" values=".35;1;.35" dur="2.4s" repeatCount="indefinite"/></path>'))


# ---------------------------------------------------------------- selos de contato

SELOS = {
    # mesmo desenho do contador de visitas (worker/src/index.mjs): pílula escura, 28 px de altura
    "linkedin": ("LinkedIn", f'<path fill="{VERDE}" fill-rule="evenodd" d="M4.5 2h15A2.5 2.5 0 0 1 22 4.5v15a2.5 2.5 0 0 1-2.5 2.5h-15'
                             f'A2.5 2.5 0 0 1 2 19.5v-15A2.5 2.5 0 0 1 4.5 2z M6.2 9.6v8.2h2.6V9.6z M7.5 5.6a1.55 1.55 0 1 0 0 3.1'
                             f' 1.55 1.55 0 0 0 0-3.1z M10.6 9.6v8.2h2.6v-4.3c0-1.1.6-1.8 1.5-1.8s1.3.6 1.3 1.7v4.4h2.6v-4.9'
                             f'c0-2.2-1.1-3.5-3-3.5-1.1 0-1.9.5-2.4 1.2V9.6z"/>'),
    "instagram": ("@the.dougz", f'<g fill="none" stroke="{VERDE}" stroke-width="2"><rect x="3" y="3" width="18" height="18" rx="5"/>'
                                f'<circle cx="12" cy="12" r="4"/></g><circle cx="17.2" cy="6.8" r="1.3" fill="{VERDE}"/>'),
    "email": ("E-mail", f'<g fill="none" stroke="{VERDE}" stroke-width="2" stroke-linejoin="round"><rect x="3" y="5" width="18" height="14" rx="2"/>'
                        f'<path d="M4 7l8 6 8-6"/></g>'),
}


def selos():
    for nome, (rotulo, glifo) in SELOS.items():
        texto = rotulo.upper()
        largura_texto = round(len(texto) * 9.2)
        largura = 10 + 14 + 8 + largura_texto + 12
        salvar(f"selos/{nome}.svg",
               f'<svg xmlns="http://www.w3.org/2000/svg" width="{largura}" height="28" viewBox="0 0 {largura} 28" role="img" aria-label="{escape(rotulo)}">'
               f'<rect x=".5" y=".5" width="{largura - 1}" height="27" rx="4" fill="#0d1117" stroke="{VERDE}" stroke-opacity=".35"/>'
               f'<svg x="10" y="7" width="14" height="14" viewBox="0 0 24 24">{glifo}</svg>'
               f'<text x="32" y="18" font-family="Verdana,DejaVu Sans,sans-serif" font-size="11" font-weight="700" '
               f'fill="{VERDE_CLARO}" textLength="{largura_texto}" lengthAdjust="spacing">{escape(texto)}</text></svg>')


# ---------------------------------------------------------------- rodapé

def rodape():
    W, H, C = 900, 54, 12
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="Fim da transmissão">
<defs>{GRADE}{recorte(W, H, C)}</defs>
{fundo(W, H, chuva(W, H, 33, 22, .22))}
{moldura(W, H, C, 14)}
<rect x="240" y="14" width="420" height="26" fill="{PRETO}" opacity=".85"/>
<text x="450" y="32" text-anchor="middle" font-family="{FONT_MONO}" font-size="13" fill="{SUAVE}"><tspan fill="{VERDE}" font-weight="700">[ EOF ]</tspan> conexão encerrada · thanks for stopping by{cursor()}</text>
</svg>'''
    salvar("rodape.svg", svg)


if __name__ == "__main__":
    cabecalho()
    for args in SECOES:
        secao(*args)
    for args in CARDS:
        card(*args)
    seguranca()
    fluxo()
    stack()
    pecas()
    selos()
    rodape()
    print("SVGs gerados em", ASSETS)
