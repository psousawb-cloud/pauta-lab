#!/usr/bin/env python3
"""Valida registos da coleção `pauta` da página Bojador 2 antes do db_write.

Uso: python3 -I validar_registo.py registos.json

O ficheiro é um objeto {"<NC8>_<ISO2>": {campos...}, ...}; a chave pode vir
também como "pauta/<NC8>_<ISO2>". Aplica as mesmas expressões que a página usa
(ver references/pagina-bojador.md). Sai com código 1 se houver erros (❌).
"""
import json
import re
import sys

LIDOS = ("taric", "restricoes", "direitos", "mencoes", "codAd", "data")
EXTRA = ("designacao", "unidadeSupl", "condicoes", "codAdTaric", "fontes",
         "estado", "nc8Fatura", "gravadoPor")
M833 = {"Y824", "L139", "L143", "Y878", "Y859"}
MCBAM = {"Y137", "Y128", "Y238", "Y134", "Y135", "Y424", "Y237"}


def tokens(v):
    return [t for t in re.split(r"[^0-9A-Za-z]+", str(v or "")) if t]


def validar(chave, r):
    erros, avisos = [], []
    k = chave.split("/", 1)[1] if chave.startswith("pauta/") else chave
    m = re.fullmatch(r"(\d{8})_([A-Z]{2})", k)
    if not m:
        erros.append(f"chave '{k}' não é <NC8>_<ISO2> (ex.: 84825000_CN)")
        nc8 = ""
    else:
        nc8 = m.group(1)
    for c, v in r.items():
        if c not in LIDOS + EXTRA:
            avisos.append(f"campo desconhecido '{c}' (a página ignora-o)")
        if not isinstance(v, str):
            erros.append(f"'{c}' tem de ser texto (string), é {type(v).__name__}")
    taric = r.get("taric", "")
    if not re.fullmatch(r"\d{10}", str(taric)):
        erros.append(f"taric '{taric}' não tem 10 dígitos: não gravar um TARIC não confirmado")
    elif nc8 and not str(taric).startswith(nc8):
        erros.append(f"taric {taric} não começa pelo NC8 da chave ({nc8})")
    direitos = str(r.get("direitos", ""))
    if not re.search(r"TPT\s*([\d,]+)\s*%", direitos):
        avisos.append("direitos sem 'TPT x %': a página mostra a adição 'sem taxa'")
    if re.search(r"TPT\s*\d+\.\d+\s*%", direitos):
        erros.append("TPT com ponto decimal: a página só lê vírgula (ex.: 'TPT 6,5 %')")
    for campo in ("mencoes", "codAd"):
        maus = [t for t in tokens(r.get(campo)) if not re.fullmatch(r"[0-9A-Z]{4}", t)]
        if maus:
            erros.append(f"{campo}: {maus} não são códigos de 4 caracteres (a página descarta-os)")
    restr = str(r.get("restricoes", ""))
    supl = str(r.get("unidadeSupl", "")).strip()
    if supl and "UNSUP" not in restr:
        erros.append("unidadeSupl preenchida mas 'UNSUP' falta em restricoes (a página não declara a unidade)")
    if "UNSUP" in restr and supl and supl.lower() not in ("p/st", "pst", "p/st."):
        avisos.append(f"unidade suplementar '{supl}': a página usa a quantidade da fatura; confirmar")
    notas = [p.strip() for p in re.split(r"[,;]", restr)
             if re.search(r"[():]|\bReg\b|\bR\.?\s*\d|\d{2,4}/\d{2,4}", p)]
    if notas:
        avisos.append(f"restricoes com notas ou bases legais: {notas} (copiar só o nome da coluna Medida da AT; o resto vai para condicoes)")
    if nc8[:2] in ("72", "73") and "IMPCTRL" in restr and "Import control" not in restr:
        avisos.append("ferro/aço com IMPCTRL: confirmar na AT se não é 'Import control' (Reg. 833/2014, Y824), que é outra medida")
    if re.search(r"ICI\s*(077|078|107)", restr) and not tokens(r.get("codAd")):
        avisos.append("ICI 077/078/107 sem codAd: a página vai avisar; escolher o Rxxx pelas regras")
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(r.get("data", ""))):
        erros.append("data não está em AAAA-MM-DD")
    if nc8[:2] in ("72", "73"):
        men = set(tokens(r.get("mencoes")))
        if not men & M833:
            avisos.append("ferro/aço sem menção do Reg. 833/2014 (Y824, L139, L143, Y878, Y859)")
        if not men & MCBAM:
            avisos.append("ferro/aço sem menção CBAM (Y137, Y128, Y238, …)")
    if r.get("codAdTaric"):
        avisos.append("codAdTaric preenchido: a página ainda não o leva ao XML; avisar o operador")
    return erros, avisos


def main():
    if len(sys.argv) != 2:
        print(__doc__)
        return 2
    with open(sys.argv[1], encoding="utf-8") as f:
        dados = json.load(f)
    if not isinstance(dados, dict):
        print("❌ o ficheiro tem de ser um objeto {chave: registo}")
        return 1
    total_erros = 0
    for chave, reg in dados.items():
        erros, avisos = validar(chave, reg if isinstance(reg, dict) else {})
        estado = "❌" if erros else ("⚠️" if avisos else "✅")
        print(f"{estado} {chave}")
        for e in erros:
            print(f"   ❌ {e}")
        for a in avisos:
            print(f"   ⚠️ {a}")
        total_erros += len(erros)
    print(f"\n{len(dados)} registo(s), {total_erros} erro(s)")
    return 1 if total_erros else 0


if __name__ == "__main__":
    sys.exit(main())
