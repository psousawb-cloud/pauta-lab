#!/usr/bin/env python3
"""Boletim / nota informativa UE para clientes da Barsan.

Uso:
  python3 -I boletim.py validar boletim.json
  python3 -I boletim.py pdf     boletim.json --pasta SAIDA
  python3 -I boletim.py email   boletim.json --pasta SAIDA [--cliente NOME]
  python3 -I boletim.py nome    boletim.json [--cliente NOME] --ext pdf

O conteúdo vem todo do JSON (ver references/esquema-json.md). O script não
pesquisa nada: valida, pagina e escreve.
"""
import argparse
import datetime as dt
import html
import json
import os
import re
import sys
from urllib.parse import urlparse

# ----------------------------------------------------------------- constantes
FASES = {
    # código: (etiqueta, significado para o cliente, cor, aplica-se já?)
    "proposta": ("Proposta", "Ainda não muda nada: é o ponto de partida e o texto vai mudar.", "#6B7280", False),
    "posicao": ("Em negociação", "Ainda não muda nada: mostra para onde vai o texto.", "#6B7280", False),
    "acordo_provisorio": ("Acordo provisório", "Texto quase final, mas ainda não é lei: a regra atual mantém-se.", "#B45309", False),
    "acordo_confirmado": ("Acordo confirmado", "Ainda falta a adoção formal pelo Parlamento e pelo Conselho.", "#B45309", False),
    "aprovado_pe": ("Aprovado pelo PE", "Falta a adoção pelo Conselho e a publicação no Jornal Oficial.", "#B45309", False),
    "adotado": ("Adotado", "É lei; falta a publicação no Jornal Oficial. Ver a data de aplicação.", "#1D4ED8", True),
    "publicado": ("Publicado no JO", "Publicado; ver a data de aplicação e preparar.", "#1D4ED8", True),
    "em_aplicacao": ("Em aplicação", "Já se aplica: agir.", "#B91C1C", True),
    "orientacao": ("Orientação", "Não é lei nova: explica como aplicar a lei existente.", "#6B7280", True),
}
PRE_ADOCAO = {k for k, v in FASES.items() if not v[3]}
OFICIAIS = ("europa.eu", "portaldasfinancas.gov.pt", "wcoomd.org")
NAVY, LIGHT, GREY, RULE = "#1F3A5F", "#EAF0F7", "#595959", "#C9D3E0"
MESES = ["janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho",
         "agosto", "setembro", "outubro", "novembro", "dezembro"]
REMETENTE = {"nome": "Paulo J. Sousa", "funcao": "Despachante Oficial n.º 714",
             "empresa": "Barsan Global Logistics Portugal", "email": "", "telefone": ""}
AVISO = ("Informação de carácter geral, preparada a partir de fontes oficiais da União Europeia "
         "nas datas indicadas. Não dispensa a análise do caso concreto nem vincula as autoridades. "
         "Os atos ainda não publicados no Jornal Oficial podem mudar até à adoção final.")

PAL_PROIBIDAS = [r"em vigor", r"entrou em vigor", r"já se aplica", r"já é aplicável",
                 r"foi aprovad[oa]s?", r"aprovad[oa]s? (hoje|ontem|definitivamente)",
                 r"foi adotad[oa]s?", r"publicad[oa]s? no (JO|Jornal Oficial)", r"é obrigatório a partir de"]
NEGACOES = re.compile(r"(não|nao|ainda|antes de|até|quando for|quando forem|após|depois de|se for|só depois)\s*(\S+\s+){0,3}$", re.I)
EMOJI = re.compile("[\U0001F300-\U0001FAFF☀-➿\U0001F000-\U0001F2FF]")


# ------------------------------------------------------------------- utilidades
def ler(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def data_iso(s):
    return dt.date.fromisoformat(s)


def dpt(s):
    """AAAA-MM-DD -> DD-MM-AAAA (deixa o texto como está se não for data)."""
    try:
        return data_iso(s).strftime("%d-%m-%Y")
    except Exception:
        return s or ""


def data_extenso(s):
    d = data_iso(s)
    return f"{d.day} de {MESES[d.month - 1]} de {d.year}"


def semana(b):
    d = data_iso(b["data"])
    ano, sem, _ = d.isocalendar()
    return ano, sem


def ident(b):
    """('NI-2026-S49', 'S49') ou com letra na avulsa."""
    ano, sem = semana(b)
    suf = f"S{sem:02d}"
    if b.get("modo") == "avulsa":
        suf += (b.get("letra") or "A").upper()
    return f"NI-{ano}-{suf}", suf


def limpa_cliente(c):
    c = re.sub(r"[^A-Za-z0-9À-ÿ-]+", "-", (c or "GERAL").strip().upper())
    return re.sub(r"-+", "-", c).strip("-") or "GERAL"


def generico(cliente):
    """Rascunho sem cliente definido (fichas por confirmar): cliente vazio ou GERAL."""
    return limpa_cliente(cliente) in ("GERAL", "CLIENTE", "GENERICO", "GENÉRICO")


def nome_ficheiro(b, cliente="GERAL", ext="pdf"):
    _, suf = ident(b)
    return f"NINF_{limpa_cliente(cliente)}_{data_iso(b['data']).strftime('%Y%m%d')}_{suf}.{ext}"


def oficial(url):
    host = (urlparse(url or "").hostname or "").lower()
    return any(host == d or host.endswith("." + d) for d in OFICIAIS)


def textos(n):
    out = []
    for k in ("titulo", "em_resumo"):
        if n.get(k):
            out.append((k, n[k]))
    for k in ("o_que_muda", "quem", "nao_afetados", "desde_quando", "o_que_fazer"):
        for t in n.get(k, []) or []:
            out.append((k, t))
    return out


# ------------------------------------------------------------------- validação
def validar(b):
    erros, avisos = [], []
    for k in ("data", "modo", "noticias"):
        if not b.get(k):
            erros.append(f"falta '{k}'")
    if erros:
        return erros, avisos
    try:
        data_iso(b["data"])
    except Exception:
        erros.append(f"data inválida: {b['data']!r} (usar AAAA-MM-DD)")
    if b["modo"] not in ("semanal", "avulsa"):
        erros.append("modo deve ser 'semanal' ou 'avulsa'")
    if b["modo"] == "semanal" and not b.get("periodo"):
        avisos.append("boletim semanal sem 'periodo' (início e fim)")
    ids = set()
    for i, n in enumerate(b["noticias"], 1):
        tag = f"notícia {i} ({n.get('id', '?')})"
        if not n.get("id"):
            erros.append(f"{tag}: falta 'id'")
        elif n["id"] in ids:
            erros.append(f"{tag}: id repetido")
        ids.add(n.get("id"))
        for k in ("titulo", "fase", "em_resumo", "o_que_muda", "quem", "desde_quando",
                  "o_que_fazer", "base_legal", "fontes"):
            if not n.get(k):
                erros.append(f"{tag}: falta '{k}'")
        if n.get("fase") and n["fase"] not in FASES:
            erros.append(f"{tag}: fase '{n['fase']}' desconhecida ({', '.join(FASES)})")
        if n.get("data_fase"):
            try:
                data_iso(n["data_fase"])
            except Exception:
                erros.append(f"{tag}: data_fase inválida {n['data_fase']!r}")
        fontes = n.get("fontes") or []
        if fontes and not any(oficial(f.get("url")) for f in fontes):
            erros.append(f"{tag}: nenhuma fonte oficial (europa.eu, AT, OMA)")
        for f in fontes:
            if not f.get("url"):
                erros.append(f"{tag}: fonte sem url ({f.get('titulo', '?')})")
            elif not oficial(f["url"]):
                avisos.append(f"{tag}: fonte secundária {f['url']} — confirmar que nada depende só dela")
        if n.get("fase") in PRE_ADOCAO:
            for campo, t in textos(n):
                for p in PAL_PROIBIDAS:
                    for m in re.finditer(p, t, re.I):
                        antes = t[max(0, m.start() - 40):m.start()]
                        if NEGACOES.search(antes):
                            continue
                        avisos.append(f"{tag} [{campo}]: «…{t[max(0, m.start()-30):m.end()+30]}…» — "
                                      f"fase '{n['fase']}' ainda não se aplica; rever a frase")
        for campo, t in textos(n) + [("base_legal", x) for x in n.get("base_legal", [])]:
            if "a confirmar" in t.lower():
                avisos.append(f"{tag} [{campo}]: tem «a confirmar» — confirmar antes de enviar ou manter conscientemente")
            if EMOJI.search(t):
                avisos.append(f"{tag} [{campo}]: emoji no texto (o PDF e os emails não levam emojis)")
    for c in b.get("calendario", []) or []:
        try:
            data_iso(c.get("data", ""))
        except Exception:
            erros.append(f"calendário: data inválida {c.get('data')!r}")
        if c.get("noticia") and c["noticia"] not in ids:
            erros.append(f"calendário: notícia '{c['noticia']}' inexistente")
    emails = {}
    for d in b.get("distribuicao", []) or []:
        tag = f"distribuição {d.get('cliente', '?')}"
        if not d.get("cliente"):
            erros.append("distribuição: entrada sem 'cliente'")
        if not d.get("noticias"):
            erros.append(f"{tag}: sem notícias (quem não tem notícias relevantes não recebe)")
        for x in d.get("noticias", []) or []:
            if x.get("id") not in ids:
                erros.append(f"{tag}: notícia '{x.get('id')}' inexistente")
            if x.get("nivel") not in ("direto", "possivel"):
                erros.append(f"{tag}: nivel deve ser 'direto' ou 'possivel'")
            if not x.get("motivo"):
                erros.append(f"{tag}: falta o motivo para '{x.get('id')}'")
        e = (d.get("email") or "").strip()
        if not e:
            avisos.append(f"{tag}: sem email — não se cria rascunho")
        elif not re.fullmatch(r"[^@\s,;]+@[^@\s,;]+\.[^@\s,;]+", e):
            erros.append(f"{tag}: email inválido {e!r} (um só endereço por cliente)")
        else:
            if e.lower() in emails:
                avisos.append(f"{tag}: mesmo email que {emails[e.lower()]}")
            emails[e.lower()] = d.get("cliente")
    return erros, avisos


# ------------------------------------------------------------------------- PDF
def registar_letra():
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    familias = [
        ("Carlito", "/usr/share/fonts/truetype/crosextra/Carlito-Regular.ttf",
         "/usr/share/fonts/truetype/crosextra/Carlito-Bold.ttf",
         "/usr/share/fonts/truetype/crosextra/Carlito-Italic.ttf"),
        ("DejaVu", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
         "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
         "/usr/share/fonts/truetype/dejavu/DejaVuSans-Oblique.ttf"),
    ]
    for nome, r, bd, it in familias:
        if all(os.path.exists(p) for p in (r, bd, it)):
            pdfmetrics.registerFont(TTFont(nome, r))
            pdfmetrics.registerFont(TTFont(nome + "-B", bd))
            pdfmetrics.registerFont(TTFont(nome + "-I", it))
            from reportlab.lib.fonts import addMapping
            addMapping(nome, 0, 0, nome)
            addMapping(nome, 1, 0, nome + "-B")
            addMapping(nome, 0, 1, nome + "-I")
            addMapping(nome, 1, 1, nome + "-B")
            return nome, nome + "-B", nome + "-I"
    return "Helvetica", "Helvetica-Bold", "Helvetica-Oblique"


def esc(t):
    return html.escape(str(t or ""), quote=False)


def gerar_pdf(b, out):
    from reportlab.lib import colors
    from reportlab.lib.enums import TA_JUSTIFY
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.lib.units import mm
    from reportlab.pdfgen import canvas as rl_canvas
    from reportlab.platypus import (CondPageBreak, KeepTogether, Paragraph, SimpleDocTemplate,
                                    Spacer, Table, TableStyle)

    R, B, I = registar_letra()
    numero, _ = ident(b)
    C = colors.HexColor
    rem = {**REMETENTE, **(b.get("remetente") or {})}

    st = {
        "body": ParagraphStyle("body", fontName=R, fontSize=9.6, leading=12.6, alignment=TA_JUSTIFY, textColor=C("#222222")),
        "cell": ParagraphStyle("cell", fontName=R, fontSize=9.2, leading=11.8, textColor=C("#222222")),
        "lab": ParagraphStyle("lab", fontName=B, fontSize=8.6, leading=10.5, textColor=C(NAVY)),
        "h1": ParagraphStyle("h1", fontName=B, fontSize=18, leading=22, textColor=C(NAVY)),
        "sub": ParagraphStyle("sub", fontName=R, fontSize=10.5, leading=13, textColor=C(GREY)),
        "h2": ParagraphStyle("h2", fontName=B, fontSize=12.5, leading=15.5, textColor=C(NAVY), spaceBefore=4),
        "sec": ParagraphStyle("sec", fontName=B, fontSize=10.5, leading=13, textColor=C(NAVY)),
        "res": ParagraphStyle("res", fontName=I, fontSize=10, leading=13, textColor=C("#222222"), alignment=TA_JUSTIFY),
        "small": ParagraphStyle("small", fontName=R, fontSize=7.6, leading=9.6, textColor=C(GREY), alignment=TA_JUSTIFY),
        "badge": ParagraphStyle("badge", fontName=B, fontSize=8, leading=10, textColor=colors.white),
        "mean": ParagraphStyle("mean", fontName=R, fontSize=8.4, leading=10.4, textColor=C(GREY)),
    }

    def P(t, s="cell"):
        return Paragraph(t, st[s])

    def lista(items):
        return [P(("&bull;&nbsp;" if len(items) > 1 else "") + esc(x)) for x in items]

    def badge(fase, data=None, extra=None):
        et, sig, cor, _ = FASES[fase]
        txt = et.upper() + (f" &middot; {dpt(data)}" if data else "")
        t = Table([[P(txt, "badge"), P(esc(sig) + (f" &nbsp;|&nbsp; {esc(extra)}" if extra else ""), "mean")]],
                  colWidths=[48 * mm, None])
        t.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (0, 0), C(cor)),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("LEFTPADDING", (0, 0), (0, 0), 5), ("RIGHTPADDING", (0, 0), (0, 0), 4),
            ("TOPPADDING", (0, 0), (-1, -1), 2.5), ("BOTTOMPADDING", (0, 0), (-1, -1), 2.5),
            ("LEFTPADDING", (1, 0), (1, 0), 7),
        ]))
        return t

    def secao(titulo):
        t = Table([[P(esc(titulo).upper(), "sec")]], colWidths=[None])
        t.setStyle(TableStyle([("LINEBELOW", (0, 0), (-1, -1), 0.8, C(NAVY)),
                               ("LEFTPADDING", (0, 0), (-1, -1), 0), ("BOTTOMPADDING", (0, 0), (-1, -1), 3)]))
        return t

    largura = A4[0] - 36 * mm
    story = []
    # ----- capa
    titulo = b.get("titulo") or ("Boletim Aduaneiro e Regulamentar UE" if b["modo"] == "semanal"
                                 else "Nota Informativa UE")
    if b["modo"] == "semanal" and b.get("periodo"):
        ano, sem = semana(b)
        sub = f"Semana {sem} &middot; {data_extenso(b['periodo'][0])} a {data_extenso(b['periodo'][1])}"
    else:
        sub = esc(b["noticias"][0].get("tema", "")) + " &middot; " + data_extenso(b["data"])
    if b.get("subtitulo"):
        sub = esc(b["subtitulo"])
    story += [P(esc(titulo), "h1"), Spacer(1, 2), P(sub, "sub"), Spacer(1, 8)]

    # ----- em resumo
    linhas = []
    resumo = b.get("em_resumo")
    for k, n in enumerate(b["noticias"]):
        txt = resumo[k] if resumo and k < len(resumo) else n["em_resumo"]
        cor = FASES[n["fase"]][2]
        linhas.append(["", P(f"<b>{esc(n.get('tema') or n['titulo'])}</b> &nbsp;<font color='{cor}'><b>"
                             f"{FASES[n['fase']][0]}</b></font><br/>{esc(txt)}")])
    caixa = Table([[P("EM RESUMO", "lab"), ""]] + linhas, colWidths=[3.2 * mm, largura - 3.2 * mm])
    est = [("BACKGROUND", (0, 0), (-1, -1), C(LIGHT)), ("SPAN", (0, 0), (1, 0)),
           ("VALIGN", (0, 0), (-1, -1), "TOP"), ("TOPPADDING", (0, 0), (-1, -1), 4),
           ("BOTTOMPADDING", (0, 0), (-1, -1), 4), ("LEFTPADDING", (1, 1), (1, -1), 8),
           ("BOX", (0, 0), (-1, -1), 0.6, C(RULE))]
    for k, n in enumerate(b["noticias"], 1):
        est.append(("BACKGROUND", (0, k), (0, k), C(FASES[n["fase"]][2])))
    caixa.setStyle(TableStyle(est))
    if len(b["noticias"]) > 1 or resumo:  # numa nota de uma só notícia, o resumo repetiria o texto
        story += [caixa, Spacer(1, 10)]

    # ----- notícias
    for k, n in enumerate(b["noticias"], 1):
        cab = [P(f"{k}.&nbsp;&nbsp;{esc(n['titulo'])}", "h2"), Spacer(1, 3),
               badge(n["fase"], n.get("data_fase"), f"Procedimento {n['procedimento']}" if n.get("procedimento") else None),
               Spacer(1, 5), P(esc(n["em_resumo"]), "res"), Spacer(1, 5)]
        linhas = [["O que muda", lista(n["o_que_muda"])], ["Quem é afetado", lista(n["quem"])]]
        if n.get("nao_afetados"):
            linhas.append(["Quem não é afetado", lista(n["nao_afetados"])])
        linhas += [["Desde quando", lista(n["desde_quando"])],
                   ["O que recomendamos", lista(n["o_que_fazer"])],
                   ["Base legal", lista(n["base_legal"])]]
        fts = []
        for f in n["fontes"]:
            dd = f" ({dpt(f['data'])})" if f.get("data") else ""
            fts.append(P(("&bull;&nbsp;" if len(n["fontes"]) > 1 else "") +
                         f"<link href='{esc(f['url'])}' color='{NAVY}'><u>{esc(f.get('titulo') or f['url'])}</u></link>{dd}"))
        linhas.append(["Fontes", fts])
        def quadro(rows):
            t = Table([[P(esc(a), "lab"), c] for a, c in rows], colWidths=[34 * mm, largura - 34 * mm])
            t.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (0, -1), C(LIGHT)), ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LINEBELOW", (0, 0), (-1, -2), 0.4, C(RULE)), ("BOX", (0, 0), (-1, -1), 0.6, C(RULE)),
                ("TOPPADDING", (0, 0), (-1, -1), 3.5), ("BOTTOMPADDING", (0, 0), (-1, -1), 3.5),
                ("LEFTPADDING", (0, 0), (-1, -1), 6),
            ]))
            return t
        # Paginação: a notícia começa onde houver pelo menos ~60 mm livres (senão, página nova);
        # o título, a fase, o resumo e a 1.ª linha do quadro ficam juntos; o resto do quadro
        # parte-se entre páginas linha a linha. Assim não ficam páginas meio vazias nem títulos órfãos.
        story += [CondPageBreak(60 * mm), KeepTogether(cab + [quadro(linhas[:1])]), quadro(linhas[1:]), Spacer(1, 12)]

    # ----- seguimento, calendário, em observação
    if b.get("seguimento"):
        story += [secao("Seguimento de notas anteriores"), Spacer(1, 4)]
        for s in b["seguimento"]:
            et = FASES.get(s.get("fase"), ("", "", GREY, False))
            link = f" <link href='{esc(s['url'])}' color='{NAVY}'><u>fonte</u></link>" if s.get("url") else ""
            story += [P(f"<b>{esc(s['titulo'])}</b> &nbsp;<font color='{et[2]}'><b>{et[0]}</b></font><br/>"
                        f"{esc(s.get('texto'))}{link}", "body"), Spacer(1, 5)]
        story.append(Spacer(1, 6))
    if b.get("calendario"):
        temas = {n["id"]: n.get("tema") or n["titulo"] for n in b["noticias"]}
        rows = [[P("Data", "badge"), P("O que acontece", "badge"), P("Tema", "badge")]]
        for c in sorted(b["calendario"], key=lambda x: x["data"]):
            rows.append([P(dpt(c["data"])), P(esc(c["evento"])), P(esc(temas.get(c.get("noticia"), "")))])
        t = Table(rows, colWidths=[24 * mm, largura - 64 * mm, 40 * mm], repeatRows=1)
        t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, 0), C(NAVY)),
                               ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, C(LIGHT)]),
                               ("VALIGN", (0, 0), (-1, -1), "TOP"), ("BOX", (0, 0), (-1, -1), 0.6, C(RULE)),
                               ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 3)]))
        story += [KeepTogether([secao("Calendário"), Spacer(1, 5), t]), Spacer(1, 12)]
    if b.get("em_observacao"):
        story += [secao("Em observação"), Spacer(1, 4)] + [P("&bull;&nbsp;" + esc(x), "body") for x in b["em_observacao"]]
        story.append(Spacer(1, 12))

    # ----- contacto e aviso
    cont = [f"<b>{esc(rem['nome'])}</b> &middot; {esc(rem['funcao'])}", esc(rem["empresa"])]
    if rem.get("email") or rem.get("telefone"):
        cont.append(" &middot; ".join(esc(x) for x in (rem.get("email"), rem.get("telefone")) if x))
    t = Table([[P("Quer saber como isto se aplica à sua operação? Fale connosco.<br/>" + "<br/>".join(cont), "cell")]],
              colWidths=[largura])
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), C(LIGHT)), ("BOX", (0, 0), (-1, -1), 0.6, C(RULE)),
                           ("LEFTPADDING", (0, 0), (-1, -1), 8), ("TOPPADDING", (0, 0), (-1, -1), 6),
                           ("BOTTOMPADDING", (0, 0), (-1, -1), 6)]))
    story += [KeepTogether([t, Spacer(1, 6), P(esc(AVISO), "small")])]

    # ----- cabeçalho e rodapé com «Página X de Y»
    class Numerado(rl_canvas.Canvas):
        def __init__(self, *a, **kw):
            super().__init__(*a, **kw)
            self._pags = []

        def showPage(self):
            self._pags.append(dict(self.__dict__))
            self._startPage()

        def save(self):
            total = len(self._pags)
            for p in self._pags:
                self.__dict__.update(p)
                self.moldura(total)
                super().showPage()
            super().save()

        def moldura(self, total):
            w, h = A4
            self.setFillColor(C(NAVY))
            self.rect(0, h - 6 * mm, w, 6 * mm, stroke=0, fill=1)
            self.setFont(B, 10.5)
            self.drawString(18 * mm, h - 15 * mm, "BARSAN GLOBAL LOGISTICS PORTUGAL")
            self.setFont(R, 8.5)
            self.setFillColor(C(GREY))
            self.drawString(18 * mm, h - 19.5 * mm, "Despacho Aduaneiro")
            self.setFillColor(C(NAVY))
            self.setFont(B, 10)
            self.drawRightString(w - 18 * mm, h - 15 * mm,
                                 "NOTA INFORMATIVA" if b["modo"] == "avulsa" else "BOLETIM INFORMATIVO")
            self.setFont(R, 8.5)
            self.setFillColor(C(GREY))
            self.drawRightString(w - 18 * mm, h - 19.5 * mm, f"{numero}  ·  {dpt(b['data'])}")
            self.setStrokeColor(C(NAVY))
            self.setLineWidth(0.8)
            self.line(18 * mm, h - 22.5 * mm, w - 18 * mm, h - 22.5 * mm)
            self.setStrokeColor(C(RULE))
            self.setLineWidth(0.5)
            self.line(18 * mm, 14 * mm, w - 18 * mm, 14 * mm)
            self.setFont(R, 7.5)
            self.setFillColor(C(GREY))
            self.drawString(18 * mm, 10 * mm, "Barsan Global Logistics Portugal  ·  Informação de carácter geral")
            self.drawRightString(w - 18 * mm, 10 * mm, f"Página {self._pageNumber} de {total}")

    doc = SimpleDocTemplate(out, pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm,
                            topMargin=28 * mm, bottomMargin=19 * mm, title=f"{numero} — {titulo}",
                            author=rem["empresa"], subject="Nota informativa aduaneira e regulamentar UE")
    doc.build(story, canvasmaker=Numerado)
    return out


# ----------------------------------------------------------------------- email
def gerar_email(b, d, pdf_nome):
    numero, _ = ident(b)
    rem = {**REMETENTE, **(b.get("remetente") or {})}
    por_id = {n["id"]: n for n in b["noticias"]}
    dest = [x for x in d["noticias"] if x["id"] in por_id]
    dest.sort(key=lambda x: 0 if x["nivel"] == "direto" else 1)
    temas = []
    for x in dest:
        t = por_id[x["id"]].get("tema") or por_id[x["id"]]["titulo"]
        if t not in temas:
            temas.append(t)
    assunto = f"Barsan | Nota informativa UE {numero}: {', '.join(temas)}"
    if len(assunto) > 110:
        assunto = assunto[:107].rstrip(" ,") + "…"
    saud = d.get("saudacao") or "Caro Cliente"
    destaque = "Em destaque" if generico(d.get("cliente")) else f"Em destaque para a {d['cliente']}"
    outras = [n for n in b["noticias"] if n["id"] not in {x["id"] for x in dest}]

    # ---- HTML (tabelas e estilos em linha, para os clientes de email)
    H = []
    a = H.append
    a("<div style=\"background:#f4f6f9;padding:16px 0;font-family:Calibri,Carlito,Arial,sans-serif;color:#222\">")
    a("<table role=\"presentation\" cellpadding=\"0\" cellspacing=\"0\" width=\"640\" align=\"center\" "
      "style=\"max-width:640px;width:100%;background:#ffffff;border:1px solid #C9D3E0\">")
    a(f"<tr><td style=\"background:{NAVY};padding:14px 22px;color:#ffffff\">"
      f"<div style=\"font-size:15px;font-weight:bold;letter-spacing:.3px\">BARSAN GLOBAL LOGISTICS PORTUGAL</div>"
      f"<div style=\"font-size:12px;opacity:.85\">Despacho Aduaneiro &middot; Nota informativa UE {numero} &middot; {dpt(b['data'])}</div>"
      f"</td></tr>")
    a("<tr><td style=\"padding:20px 22px 6px 22px;font-size:14px;line-height:1.5\">")
    a(f"<p style=\"margin:0 0 10px 0\">{esc(saud)},</p>")
    if d.get("intro"):
        a(f"<p style=\"margin:0 0 14px 0\">{esc(d['intro'])}</p>")
    a(f"<p style=\"margin:0 0 6px 0;font-weight:bold;color:{NAVY}\">{esc(destaque)}</p>")
    a("</td></tr>")
    for x in dest:
        n = por_id[x["id"]]
        et, sig, cor, _ = FASES[n["fase"]]
        acoes = "".join(f"<li style=\"margin:0 0 3px 0\">{esc(t)}</li>" for t in n["o_que_fazer"][:3])
        a("<tr><td style=\"padding:6px 22px\">")
        a(f"<table role=\"presentation\" width=\"100%\" cellpadding=\"0\" cellspacing=\"0\" "
          f"style=\"border:1px solid #C9D3E0;border-left:5px solid {cor}\"><tr><td style=\"padding:10px 12px;font-size:14px;line-height:1.45\">")
        a(f"<div style=\"font-weight:bold;color:{NAVY};font-size:15px\">{esc(n['titulo'])}</div>")
        a(f"<div style=\"margin:4px 0 6px 0\"><span style=\"background:{cor};color:#fff;font-size:11px;font-weight:bold;"
          f"padding:2px 7px;border-radius:3px\">{et.upper()}</span> "
          f"<span style=\"color:{GREY};font-size:12px\">{esc(sig)}</span></div>")
        a(f"<div>{esc(n['em_resumo'])}</div>")
        a(f"<div style=\"margin-top:6px;color:{GREY};font-size:12.5px\"><i>Porque lhe interessa:</i> {esc(x['motivo'])}</div>")
        a(f"<div style=\"margin-top:6px;font-weight:bold;font-size:13px\">O que recomendamos</div>"
          f"<ul style=\"margin:3px 0 0 18px;padding:0;font-size:13.5px\">{acoes}</ul>")
        a("</td></tr></table></td></tr>")
    a("<tr><td style=\"padding:12px 22px 4px 22px;font-size:14px;line-height:1.5\">")
    if outras:
        a("<p style=\"margin:0 0 4px 0\">Na nota em anexo encontra também:</p><ul style=\"margin:0 0 10px 18px;padding:0\">")
        for n in outras:
            a(f"<li>{esc(n['titulo'])} <span style=\"color:{GREY};font-size:12px\">({FASES[n['fase']][0].lower()})</span></li>")
        a("</ul>")
    a(f"<p style=\"margin:0 0 10px 0\">A nota completa, com a base legal e as fontes oficiais, segue em anexo "
      f"(<i>{esc(pdf_nome)}</i>). Se quiser avaliar o impacto na vossa operação, estamos ao dispor.</p>")
    a("<p style=\"margin:14px 0 2px 0\">Com os melhores cumprimentos,</p>")
    a(f"<p style=\"margin:0\"><b>{esc(rem['nome'])}</b><br/>{esc(rem['funcao'])}<br/>{esc(rem['empresa'])}")
    for k in ("email", "telefone"):
        if rem.get(k):
            a(f"<br/>{esc(rem[k])}")
    a("</p></td></tr>")
    a(f"<tr><td style=\"padding:12px 22px 16px 22px;font-size:11px;line-height:1.4;color:{GREY};border-top:1px solid #C9D3E0\">"
      f"{esc(AVISO)}</td></tr>")
    a("</table></div>")
    corpo_html = "\n".join(H)

    # ---- texto simples
    T = [f"{saud},", ""]
    if d.get("intro"):
        T += [d["intro"], ""]
    T += [destaque + ":", ""]
    for x in dest:
        n = por_id[x["id"]]
        T += [f"- {n['titulo']} [{FASES[n['fase']][0]}]", f"  {n['em_resumo']}",
              f"  Porque lhe interessa: {x['motivo']}", "  O que recomendamos:"]
        T += [f"    * {t}" for t in n["o_que_fazer"][:3]]
        T.append("")
    if outras:
        T.append("Na nota em anexo encontra também:")
        T += [f"- {n['titulo']} ({FASES[n['fase']][0].lower()})" for n in outras]
        T.append("")
    T += [f"A nota completa, com a base legal e as fontes oficiais, segue em anexo ({pdf_nome}). "
          "Se quiser avaliar o impacto na vossa operação, estamos ao dispor.", "",
          "Com os melhores cumprimentos,", rem["nome"], rem["funcao"], rem["empresa"]]
    T += [rem[k] for k in ("email", "telefone") if rem.get(k)]
    T += ["", "--", AVISO]
    return assunto, corpo_html, "\n".join(T)


# ------------------------------------------------------------------------ main
def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("acao", choices=["validar", "pdf", "email", "nome"])
    ap.add_argument("json")
    ap.add_argument("--pasta", default=".")
    ap.add_argument("--cliente")
    ap.add_argument("--ext", default="pdf")
    a = ap.parse_args()
    b = ler(a.json)

    if a.acao == "nome":
        print(nome_ficheiro(b, a.cliente or "GERAL", a.ext))
        return 0

    erros, avisos = validar(b)
    if a.acao == "validar":
        for e in erros:
            print("❌", e)
        for w in avisos:
            print("⚠️ ", w)
        if not erros and not avisos:
            print("✅ sem erros nem avisos")
        elif not erros:
            print(f"✅ sem erros · {len(avisos)} aviso(s) para rever")
        return 1 if erros else 0
    if erros:
        print("❌ JSON com erros; correr primeiro 'validar':", *erros, sep="\n  ")
        return 1

    os.makedirs(a.pasta, exist_ok=True)
    pdf_nome = nome_ficheiro(b, "GERAL", "pdf")
    if a.acao == "pdf":
        out = gerar_pdf(b, os.path.join(a.pasta, pdf_nome))
        print(os.path.abspath(out))
        return 0

    # email
    dist = b.get("distribuicao") or []
    if a.cliente:
        dist = [d for d in dist if limpa_cliente(d["cliente"]) == limpa_cliente(a.cliente)]
        if not dist:
            print(f"❌ cliente {a.cliente!r} não está na distribuição")
            return 1
    indice = []
    for d in dist:
        assunto, corpo, texto = gerar_email(b, d, pdf_nome)
        h = os.path.join(a.pasta, nome_ficheiro(b, d["cliente"], "html"))
        t = os.path.join(a.pasta, nome_ficheiro(b, d["cliente"], "txt"))
        with open(h, "w", encoding="utf-8") as f:
            f.write(corpo)
        with open(t, "w", encoding="utf-8") as f:
            f.write(texto)
        indice.append({"cliente": d["cliente"], "para": d.get("email") or "", "assunto": assunto,
                       "html": os.path.abspath(h), "texto": os.path.abspath(t),
                       "anexo": os.path.abspath(os.path.join(a.pasta, pdf_nome)),
                       "criar_rascunho": bool(d.get("email"))})
        print(f"{'✉️ ' if d.get('email') else '❓'} {d['cliente']}: {assunto}")
    ind = os.path.join(a.pasta, nome_ficheiro(b, "EMAILS", "json"))
    with open(ind, "w", encoding="utf-8") as f:
        json.dump(indice, f, ensure_ascii=False, indent=1)
    print("índice:", os.path.abspath(ind))
    return 0


if __name__ == "__main__":
    sys.exit(main())
