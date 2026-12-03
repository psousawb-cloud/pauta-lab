#!/usr/bin/env python3
"""Boletim aduaneiro UE de uma página para os clientes da Barsan.

Uso:
  python3 -I boletim.py validar boletim.json
  python3 -I boletim.py pdf     boletim.json --pasta SAIDA
  python3 -I boletim.py email   boletim.json --pasta SAIDA     (gera também o PDF, para o anexo do .eml)
  python3 -I boletim.py nome    boletim.json --ext pdf

O conteúdo vem todo do JSON (references/esquema-json.md). O script não pesquisa
nada: valida, pagina numa só folha A4 e escreve o PDF, o email e o .eml para o Outlook.
"""
import argparse
import datetime as dt
import html
import json
import os
import re
import sys
from email.message import EmailMessage
from urllib.parse import urlparse

# ----------------------------------------------------------------- constantes
FASES = {
    # código: (etiqueta, cor, já se aplica?)
    "proposta": ("Proposta", "#6B7280", False),
    "posicao": ("Em negociação", "#6B7280", False),
    "acordo_provisorio": ("Acordo provisório", "#B45309", False),
    "acordo_confirmado": ("Acordo confirmado", "#B45309", False),
    "aprovado_pe": ("Aprovado pelo PE", "#B45309", False),
    "adotado": ("Adotado", "#1D4ED8", True),
    "publicado": ("Publicado no JO", "#1D4ED8", True),
    "em_aplicacao": ("Já se aplica", "#B91C1C", True),
    "orientacao": ("Orientação", "#6B7280", True),
}
LEGENDA = [("#6B7280", "em preparação"), ("#B45309", "acordado, ainda não se aplica"),
           ("#1D4ED8", "lei publicada, aplica-se na data indicada"), ("#B91C1C", "já se aplica")]
PRE_ADOCAO = {k for k, v in FASES.items() if not v[2]}
OFICIAIS = ("europa.eu", "portaldasfinancas.gov.pt", "wcoomd.org")
LIMITES = {"titulo": 90, "o_que_e": 220, "quando": 70, "o_que_fazer": 140}
MAX_NOTICIAS = 6
NAVY, LIGHT, GREY, RULE = "#1F3A5F", "#EAF0F7", "#595959", "#C9D3E0"
MESES = ["janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho",
         "agosto", "setembro", "outubro", "novembro", "dezembro"]
REMETENTE = {"departamento": "Departamento Aduaneiro", "empresa": "Barsan Global Logistics Portugal",
             "email": "", "telefone": ""}
FECHO = "Quer saber mais? Pergunte-nos."
AVISO = ("Informação geral, preparada a partir de fontes oficiais da União Europeia nas datas indicadas. "
         "Não dispensa a análise do caso concreto. Os atos ainda não publicados no Jornal Oficial podem mudar.")
SAIR = "Se preferir não receber esta informação, responda a este email com a palavra «remover»."

PAL_PROIBIDAS = [r"em vigor", r"entrou em vigor", r"já se aplica", r"já é aplicável",
                 r"foi aprovad[oa]s?", r"aprovad[oa]s? (hoje|ontem|definitivamente)",
                 r"foi adotad[oa]s?", r"publicad[oa]s? no (JO|Jornal Oficial)", r"é obrigatório a partir de"]
NEGACOES = re.compile(r"(não|nao|ainda|antes de|até|quando for|quando forem|após|depois de|se for|só depois)\s*(\S+\s+){0,3}$", re.I)
EMOJI = re.compile("[\U0001F300-\U0001FAFF☀-➿\U0001F000-\U0001F2FF]")
CAMPOS_CLIENTE = ("titulo", "o_que_e", "quando", "o_que_fazer")


# ------------------------------------------------------------------- utilidades
def ler(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def data_iso(s):
    return dt.date.fromisoformat(s)


def dpt(s):
    try:
        return data_iso(s).strftime("%d-%m-%Y")
    except Exception:
        return s or ""


def data_curta(s):
    d = data_iso(s)
    return f"{d.day} de {MESES[d.month - 1]}"


def semana(b):
    ano, sem, _ = data_iso(b["data"]).isocalendar()
    return ano, sem


def ident(b):
    ano, sem = semana(b)
    suf = f"S{sem:02d}"
    if b.get("modo") == "avulsa":
        suf += (b.get("letra") or "A").upper()
    return f"NI-{ano}-{suf}", suf


def nome_ficheiro(b, ext="pdf"):
    _, suf = ident(b)
    return f"NINF_GERAL_{data_iso(b['data']).strftime('%Y%m%d')}_{suf}.{ext}"


def oficial(url):
    host = (urlparse(url or "").hostname or "").lower()
    return any(host == d or host.endswith("." + d) for d in OFICIAIS)


def esc(t):
    return html.escape(str(t or ""), quote=False)


def periodo_txt(b):
    if b.get("modo") == "semanal" and b.get("periodo"):
        _, sem = semana(b)
        return f"Semana {sem} · {data_curta(b['periodo'][0])} a {data_curta(b['periodo'][1])} de {data_iso(b['periodo'][1]).year}"
    d = data_iso(b["data"])
    return f"{d.day} de {MESES[d.month - 1]} de {d.year}"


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
    if len(b["noticias"]) > MAX_NOTICIAS:
        erros.append(f"{len(b['noticias'])} notícias: o máximo é {MAX_NOTICIAS} (ficam as que pedem ação mais cedo)")
    ids = set()
    for i, n in enumerate(b["noticias"], 1):
        tag = f"notícia {i} ({n.get('id', '?')})"
        if not n.get("id"):
            erros.append(f"{tag}: falta 'id'")
        elif n["id"] in ids:
            erros.append(f"{tag}: id repetido")
        ids.add(n.get("id"))
        for k in ("tema", "titulo", "o_que_e", "fase", "quando", "o_que_fazer", "fonte"):
            if not n.get(k):
                erros.append(f"{tag}: falta '{k}'")
        if n.get("fase") and n["fase"] not in FASES:
            erros.append(f"{tag}: fase '{n['fase']}' desconhecida ({', '.join(FASES)})")
        if n.get("data_fase"):
            try:
                data_iso(n["data_fase"])
            except Exception:
                erros.append(f"{tag}: data_fase inválida {n['data_fase']!r}")
        f = n.get("fonte") or {}
        if f and not f.get("url"):
            erros.append(f"{tag}: fonte sem url")
        elif f and not oficial(f["url"]):
            erros.append(f"{tag}: a fonte mostrada ao cliente tem de ser oficial (europa.eu, AT, OMA): {f['url']}")
        for k, lim in LIMITES.items():
            if len(n.get(k) or "") > lim:
                avisos.append(f"{tag} [{k}]: {len(n[k])} caracteres (limite ~{lim}) — encurtar")
        for k in CAMPOS_CLIENTE:
            t = n.get(k) or ""
            if n.get("fase") in PRE_ADOCAO:
                for p in PAL_PROIBIDAS:
                    for m in re.finditer(p, t, re.I):
                        if NEGACOES.search(t[max(0, m.start() - 40):m.start()]):
                            continue
                        avisos.append(f"{tag} [{k}]: «…{t[max(0, m.start()-30):m.end()+30]}…» — "
                                      f"fase '{n['fase']}' ainda não se aplica; rever a frase")
            if "a confirmar" in t.lower():
                avisos.append(f"{tag} [{k}]: «a confirmar» em texto para o cliente — confirmar ou tirar")
            if EMOJI.search(t):
                avisos.append(f"{tag} [{k}]: emoji no texto (o boletim não leva emojis)")
    return erros, avisos


# ------------------------------------------------------------------------- PDF
def registar_letra():
    from reportlab.lib.fonts import addMapping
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
            addMapping(nome, 0, 0, nome)
            addMapping(nome, 1, 0, nome + "-B")
            addMapping(nome, 0, 1, nome + "-I")
            addMapping(nome, 1, 1, nome + "-B")
            return nome, nome + "-B", nome + "-I"
    return "Helvetica", "Helvetica-Bold", "Helvetica-Oblique"


def letra_simbolos():
    """Letra com o quadrado da legenda (U+25A0); a Carlito não o tem."""
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    p = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
    if os.path.exists(p):
        pdfmetrics.registerFont(TTFont("Simbolos", p))
        return "Simbolos"
    return None


class MaisDeUmaPagina(Exception):
    pass


def gerar_pdf(b, out):
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.lib.units import mm
    from reportlab.pdfgen import canvas as rl_canvas
    from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

    R, B, I = registar_letra()
    SIM = letra_simbolos()
    numero, _ = ident(b)
    C = colors.HexColor
    rem = {**REMETENTE, **(b.get("remetente") or {})}
    st = {
        "h1": ParagraphStyle("h1", fontName=B, fontSize=16, leading=19, textColor=C(NAVY)),
        "sub": ParagraphStyle("sub", fontName=R, fontSize=9.5, leading=12, textColor=C(GREY)),
        "intro": ParagraphStyle("intro", fontName=R, fontSize=9.6, leading=12.4, textColor=C("#222222")),
        "th": ParagraphStyle("th", fontName=B, fontSize=8.4, leading=10, textColor=colors.white),
        "tit": ParagraphStyle("tit", fontName=B, fontSize=9.8, leading=11.8, textColor=C(NAVY)),
        "txt": ParagraphStyle("txt", fontName=R, fontSize=9, leading=11.2, textColor=C("#222222")),
        "fon": ParagraphStyle("fon", fontName=R, fontSize=7.3, leading=9, textColor=C(GREY)),
        "fase": ParagraphStyle("fase", fontName=B, fontSize=8.4, leading=10),
        "leg": ParagraphStyle("leg", fontName=R, fontSize=7.4, leading=9.4, textColor=C(GREY)),
        "fecho": ParagraphStyle("fecho", fontName=B, fontSize=12, leading=15, textColor=C(NAVY)),
        "cont": ParagraphStyle("cont", fontName=R, fontSize=8.8, leading=11.2, textColor=C("#222222")),
        "small": ParagraphStyle("small", fontName=R, fontSize=7, leading=8.8, textColor=C(GREY)),
    }

    def P(t, s="txt"):
        return Paragraph(t, st[s])

    largura = A4[0] - 32 * mm
    story = [P("Informação Aduaneira e Regulamentar UE", "h1"), Spacer(1, 1),
             P(esc(periodo_txt(b)) + " &middot; o que muda para o seu negócio", "sub"), Spacer(1, 6)]
    if b.get("intro"):
        story += [P(esc(b["intro"]), "intro"), Spacer(1, 6)]

    # ---- quadro de notícias breves
    W = [2.2 * mm, 76 * mm, 25 * mm, 27 * mm]
    W.append(largura - sum(W))
    rows = [["", P("Novidade", "th"), P("Situação", "th"), P("Aplica-se", "th"), P("O que fazer", "th")]]
    for n in b["noticias"]:
        et, cor, _ = FASES[n["fase"]]
        f = n["fonte"]
        fonte = (f"Fonte: <link href='{esc(f['url'])}' color='{NAVY}'><u>{esc(f.get('titulo') or 'comunicado')}</u></link>"
                 + (f", {dpt(f['data'])}" if f.get("data") else ""))
        rows.append(["",
                     [P(f"{esc(n['tema']).upper()} &middot; {esc(n['titulo'])}", "tit"), Spacer(1, 1.5),
                      P(esc(n["o_que_e"])), Spacer(1, 1.5), P(fonte, "fon")],
                     P(f"<font color='{cor}'>{et}</font>" + (f"<br/><font size='7.4' color='{GREY}'>{dpt(n['data_fase'])}</font>"
                                                            if n.get("data_fase") else ""), "fase"),
                     P(esc(n["quando"])),
                     P(esc(n["o_que_fazer"]))])
    t = Table(rows, colWidths=W, repeatRows=1)
    est = [("BACKGROUND", (0, 0), (-1, 0), C(NAVY)), ("VALIGN", (0, 0), (-1, -1), "TOP"),
           ("LINEBELOW", (0, 1), (-1, -2), 0.4, C(RULE)), ("BOX", (0, 0), (-1, -1), 0.6, C(RULE)),
           ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 4.5),
           ("LEFTPADDING", (0, 0), (0, -1), 0), ("RIGHTPADDING", (0, 0), (0, -1), 0),
           ("LEFTPADDING", (1, 0), (-1, -1), 5), ("RIGHTPADDING", (1, 0), (-1, -1), 4)]
    for k, n in enumerate(b["noticias"], 1):
        est.append(("BACKGROUND", (0, k), (0, k), C(FASES[n["fase"]][1])))
        if k % 2 == 0:
            est.append(("BACKGROUND", (1, k), (-1, k), C("#F7F9FC")))
    t.setStyle(TableStyle(est))
    story += [t, Spacer(1, 4)]
    story.append(P("Situação: " + " &nbsp;&middot;&nbsp; ".join(
        (f"<font name='{SIM}' color='{c}'>&#9632;</font> " if SIM else f"<font color='{c}'><b>|</b></font> ") + txt
        for c, txt in LEGENDA), "leg"))
    story.append(Spacer(1, 9))

    # ---- fecho fixo
    cont = [f"{esc(rem['departamento'])} &middot; {esc(rem['empresa'])}"]
    extra = " &middot; ".join(esc(x) for x in (rem.get("email"), rem.get("telefone")) if x)
    if extra:
        cont.append(extra)
    caixa = Table([[P(FECHO, "fecho")], [P("<br/>".join(cont), "cont")]], colWidths=[largura])
    caixa.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), C(LIGHT)), ("BOX", (0, 0), (-1, -1), 0.6, C(RULE)),
                               ("LINEBEFORE", (0, 0), (0, -1), 3, C(NAVY)),
                               ("LEFTPADDING", (0, 0), (-1, -1), 9), ("TOPPADDING", (0, 0), (-1, -1), 4),
                               ("BOTTOMPADDING", (0, 0), (-1, -1), 4)]))
    story += [caixa, Spacer(1, 5), P(esc(AVISO), "small")]

    paginas = {}

    class Moldura(rl_canvas.Canvas):
        def __init__(self, *a, **kw):
            super().__init__(*a, **kw)
            self._pags = []

        def showPage(self):
            self._pags.append(dict(self.__dict__))
            self._startPage()

        def save(self):
            paginas["total"] = len(self._pags)
            for p in self._pags:
                self.__dict__.update(p)
                self.moldura()
                super().showPage()
            super().save()

        def moldura(self):
            w, h = A4
            self.setFillColor(C(NAVY))
            self.rect(0, h - 5 * mm, w, 5 * mm, stroke=0, fill=1)
            self.setFont(B, 10.5)
            self.drawString(16 * mm, h - 13.5 * mm, "BARSAN GLOBAL LOGISTICS PORTUGAL")
            self.setFont(R, 8.5)
            self.setFillColor(C(GREY))
            self.drawString(16 * mm, h - 17.8 * mm, rem["departamento"])
            self.setFillColor(C(NAVY))
            self.setFont(B, 9.5)
            self.drawRightString(w - 16 * mm, h - 13.5 * mm, "INFORMAÇÃO AOS CLIENTES")
            self.setFont(R, 8.5)
            self.setFillColor(C(GREY))
            self.drawRightString(w - 16 * mm, h - 17.8 * mm, f"N.º {numero}  ·  {dpt(b['data'])}")
            self.setStrokeColor(C(NAVY))
            self.setLineWidth(0.8)
            self.line(16 * mm, h - 20.5 * mm, w - 16 * mm, h - 20.5 * mm)

    doc = SimpleDocTemplate(out, pagesize=A4, leftMargin=16 * mm, rightMargin=16 * mm,
                            topMargin=25 * mm, bottomMargin=12 * mm, title=f"{numero} — Informação Aduaneira UE",
                            author=rem["empresa"], subject="Informação aduaneira e regulamentar UE")
    doc.build(story, canvasmaker=Moldura)
    if paginas.get("total", 1) > 1:
        os.remove(out)
        raise MaisDeUmaPagina(f"o boletim ocupa {paginas['total']} páginas: encurtar o texto ou tirar a linha menos urgente")
    return out


# ----------------------------------------------------------------------- email
def gerar_email(b, pdf_nome):
    numero, _ = ident(b)
    temas = []
    for n in b["noticias"]:
        if n["tema"] not in temas:
            temas.append(n["tema"])
    assunto = f"Barsan | Informação aduaneira UE: {', '.join(temas)}"
    if b.get("modo") == "semanal":
        _, sem = semana(b)
        assunto = f"Barsan | Informação aduaneira UE, semana {sem}: {', '.join(temas)}"
    if len(assunto) > 110:
        assunto = assunto[:107].rstrip(" ,") + "…"
    intro = b.get("intro") or "Resumimos as novidades da União Europeia com impacto para quem importa e exporta."

    H = []
    a = H.append
    a("<div style=\"font-family:Calibri,Carlito,Arial,sans-serif;color:#222;font-size:14px;line-height:1.45\">")
    a("<p style=\"margin:0 0 10px 0\">Caro Cliente,</p>")
    a(f"<p style=\"margin:0 0 12px 0\">{esc(intro)}</p>")
    a("<table role=\"presentation\" cellpadding=\"0\" cellspacing=\"0\" width=\"100%\" style=\"max-width:640px;border-collapse:collapse\">")
    for n in b["noticias"]:
        et, cor, _ = FASES[n["fase"]]
        f = n["fonte"]
        a(f"<tr><td style=\"border-left:5px solid {cor};border-bottom:1px solid {RULE};padding:9px 12px\">")
        a(f"<div style=\"font-weight:bold;color:{NAVY}\">{esc(n['tema']).upper()} &middot; {esc(n['titulo'])} "
          f"<span style=\"background:{cor};color:#fff;font-size:11px;font-weight:bold;padding:1px 6px;border-radius:3px;"
          f"white-space:nowrap\">{et.upper()}</span></div>")
        a(f"<div style=\"margin-top:3px\">{esc(n['o_que_e'])}</div>")
        a(f"<div style=\"margin-top:3px;font-size:13px\"><b>Aplica-se:</b> {esc(n['quando'])} &nbsp;&middot;&nbsp; "
          f"<b>O que fazer:</b> {esc(n['o_que_fazer'])} &nbsp;&middot;&nbsp; "
          f"<a href=\"{esc(f['url'])}\" style=\"color:{NAVY}\">fonte</a></div>")
        a("</td></tr>")
    a("</table>")
    a(f"<p style=\"margin:14px 0 4px 0;font-weight:bold;color:{NAVY};font-size:15px\">{FECHO}</p>")
    a(f"<p style=\"margin:0 0 12px 0\">Basta responder a este email. Segue também em anexo a versão de uma página "
      f"(<i>{esc(pdf_nome)}</i>), para arquivar ou partilhar.</p>")
    a(f"<p style=\"margin:0 0 4px 0;font-size:11px;color:{GREY}\">{esc(AVISO)}</p>")
    a(f"<p style=\"margin:0;font-size:11px;color:{GREY}\">{esc(SAIR)}</p>")
    a("<p style=\"margin:14px 0 0 0\">Com os melhores cumprimentos,</p>")
    a("</div>")
    corpo = "\n".join(H)

    T = ["Caro Cliente,", "", intro, ""]
    for n in b["noticias"]:
        T += [f"- {n['tema'].upper()} · {n['titulo']} [{FASES[n['fase']][0]}]", f"  {n['o_que_e']}",
              f"  Aplica-se: {n['quando']}", f"  O que fazer: {n['o_que_fazer']}", f"  Fonte: {n['fonte']['url']}", ""]
    T += [FECHO, f"Basta responder a este email. Segue também em anexo a versão de uma página ({pdf_nome}).", "",
          AVISO, SAIR, "", "Com os melhores cumprimentos,"]
    return assunto, corpo, "\n".join(T)


def gerar_eml(assunto, corpo, texto, pdf_path, out):
    """Rascunho para abrir no Outlook (X-Unsent: 1): sem destinatários; os clientes vão em Bcc."""
    m = EmailMessage()
    m["Subject"] = assunto
    m["X-Unsent"] = "1"
    m.set_content(texto)
    m.add_alternative(corpo, subtype="html")
    with open(pdf_path, "rb") as f:
        m.add_attachment(f.read(), maintype="application", subtype="pdf", filename=os.path.basename(pdf_path))
    with open(out, "wb") as f:
        f.write(bytes(m))
    return out


# ------------------------------------------------------------------------ main
def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("acao", choices=["validar", "pdf", "email", "nome"])
    ap.add_argument("json")
    ap.add_argument("--pasta", default=".")
    ap.add_argument("--ext", default="pdf")
    a = ap.parse_args()
    b = ler(a.json)

    if a.acao == "nome":
        print(nome_ficheiro(b, a.ext))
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
    pdf = os.path.join(a.pasta, nome_ficheiro(b, "pdf"))
    try:
        gerar_pdf(b, pdf)
    except MaisDeUmaPagina as e:
        print("❌", e)
        return 2
    if a.acao == "pdf":
        print(os.path.abspath(pdf))
        return 0

    assunto, corpo, texto = gerar_email(b, os.path.basename(pdf))
    saidas = {}
    for ext, conteudo in (("html", corpo), ("txt", texto)):
        p = os.path.join(a.pasta, nome_ficheiro(b, ext))
        with open(p, "w", encoding="utf-8") as f:
            f.write(conteudo)
        saidas[ext] = p
    saidas["eml"] = gerar_eml(assunto, corpo, texto, pdf, os.path.join(a.pasta, nome_ficheiro(b, "eml")))
    print("Assunto:", assunto)
    for k in ("eml", "html", "txt"):
        print(f"{k}: {os.path.abspath(saidas[k])}")
    print(f"pdf: {os.path.abspath(pdf)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
