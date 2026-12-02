import sys, re
F = sys.argv[1]
s = open(F, encoding="utf-8").read()

def rep(old, new, count=1):
    global s
    n = s.count(old)
    if n != count:
        raise SystemExit(f"esperava {count}x, encontrei {n}x: {old[:90]!r}")
    s = s.replace(old, new)

# ---------- identidade ----------
rep('<title>Bojador 2</title>', '<title>Bojador 3</title>')
rep('<h1>Bojador</h1><p class="muted small">Agente aduaneiro · escolhes o que queres, entram os documentos, sai o resultado</p>',
    '<h1>Bojador 3</h1><p class="muted small">Agente aduaneiro · largas os documentos, o Bojador escolhe o serviço e o despachante valida</p>')
rep('bojador2-modelo', 'bojador3-modelo', 2)
rep('wb.creator = "Bojador 2"', 'wb.creator = "Bojador 3"')

# ---------- estilos da triagem ----------
rep('</style>', r'''/* triagem automática: medidor dos 100 e faixa do serviço escolhido */
.meter{height:10px;border-radius:999px;background:var(--bg);border:1px solid var(--line);overflow:hidden}
.meter>i{display:block;height:100%;background:var(--gold-b)}
.meter.ok>i{background:var(--ok)}
.trihead{display:flex;flex-wrap:wrap;gap:6px 14px;align-items:flex-end;justify-content:space-between}
.trihead .svc{font-family:var(--display);font-size:24px;font-weight:600;line-height:1.15}
.banner{display:flex;flex-wrap:wrap;gap:8px 14px;align-items:center;justify-content:space-between;border:1px solid var(--line);border-left:4px solid var(--gold-b);border-radius:10px;padding:10px 14px;background:var(--bg)}
label.check input{width:auto;margin:0}
</style>''')
rep('  <section class="zone" id="z6">',
    '  <section class="zone" id="z7" hidden><h2><span class="znum">⚑</span>Triagem automática <span class="hsub">O despachante valida os primeiros 100 processos; depois o Bojador escolhe sozinho</span></h2><div class="stack" id="z7-body"></div></section>\n  <section class="zone" id="z6">')

# ---------- estado ----------
rep('assist:"proc", cmd:"DAIN", modoClass:"rumo", reg:"AA-AUTO", modo:"dain", resposta:null };',
    'assist:"proc", cmd:"AUTO", grupo:"Automático", modoClass:"rumo", reg:"AA-AUTO", modo:"auto", resposta:null, tri:null, leitura:null, triagens:[], processos:[], userFn:null, validarSempre:(()=>{ try { return localStorage.getItem("bojador3-validar") === "1"; } catch(e){ return false; } })() };')
rep('const SAI = c => ({DAIN:"Excel + XML",', 'const SAI = c => ({AUTO:"Escolhe o serviço", DAIN:"Excel + XML",')
rep('const CMDS = [\n  ["Importação",', 'const CMDS = [\n  ["Automático", [["AUTO","Automático: o Bojador lê os documentos e escolhe o serviço",1]]],\n  ["Importação",')
rep('const ehDain = () => S.assist === "proc" && S.cmd === "DAIN";',
    'const ehDain = () => S.assist === "proc" && S.cmd === "DAIN";\nconst ehAuto = () => S.assist === "proc" && S.cmd === "AUTO";')
rep('S.modo = ehDain() ? "dain" : "texto"; if (S.modo === "texto"', 'S.modo = ehDain() ? "dain" : ehAuto() ? "auto" : "texto"; if (S.modo === "texto"')

# ---------- gravação de qualquer processo DAIN (no Bojador 2 só o exemplo ficava gravado) ----------
rep('''  if (!S.db || !ehDemo()) return;
  try { await S.db.doc("processos/"+P.id).set({decisoes:S.proc.decisoes, campos:S.proc.campos, cliente:P.cliente, mrn:P.mrn}); }''',
    '''  if (!S.db) return;
  const d = {decisoes:S.proc.decisoes, campos:S.proc.campos, cliente:P.cliente, mrn:P.mrn, fatura:P.fatura||"", tipo:"DAIN", em:P.em||"", atualizado:new Date().toISOString()};
  /* processos lidos de documentos: guarda também o cabeçalho e as linhas, em JSON, para reabrir sem voltar a ler */
  if (!ehDemo()) Object.assign(d, {PJson:JSON.stringify(P), linhasJson:JSON.stringify(LINES), triagem:P.triagem||""});
  try { await S.db.doc("processos/"+P.id).set(d); }''')

# ---------- visibilidade e render ----------
rep('  const vazio = S.modo === "texto" && !S.resposta;\n  document.getElementById("z2").hidden = vazio; document.getElementById("z3").hidden = vazio;',
    '  const auto = S.modo === "auto", vazio = (S.modo === "texto" && !S.resposta) || (auto && !S.tri && !S.aLer);\n  document.getElementById("z2").hidden = vazio; document.getElementById("z3").hidden = vazio || auto;\n  document.getElementById("z7").hidden = S.assist !== "proc" || !(auto || S.triagens.length);')
rep('  document.getElementById("z5").hidden = vazio; renderEvolucao();', '  document.getElementById("z5").hidden = vazio || auto; renderEvolucao();')
rep('function render(){ renderEntrada(); if (S.modo === "texto"){', 'function render(){ renderEntrada(); renderPainelTriagem(); if (S.modo === "auto"){ renderTriagem(); } else if (S.modo === "texto"){')

# ---------- entrada ----------
rep('onclick:para(()=>{ S.grupo = g[0]; renderEntrada(); })}, g[0])',
    'onclick:para(()=>{ S.grupo = g[0]; if (g[0] === "Automático") escolher("proc","AUTO"); else renderEntrada(); })}, g[0])')
rep('  put("z1-body", \n    grelha, sub,', '  put("z1-body", \n    bannerTri(), grelha, S.assist === "proc" ? listaProcessos() : null, sub,')
rep('onclick:()=>{ S.docs.splice(k,1); renderEntrada(); }', 'onclick:()=>{ S.docs.splice(k,1); if (S.tri && !S.tri.final) S.tri = null; render(); }')
rep('T && !comFich() ? "O teu pedido, dados ou texto a tratar" : "Notas ou instruções (opcional)"',
    'ehAuto() ? "Notas para o Bojador (opcional): cliente, urgência, o que pretendes" : T && !comFich() ? "O teu pedido, dados ou texto a tratar" : "Notas ou instruções (opcional)"')
rep('S.aLer ? (T && !comFich() ? "A analisar" : "A processar") : (T && !comFich() ? "Analisar →" : "Processar →")',
    'S.aLer ? (ehAuto() ? "A identificar" : T && !comFich() ? "A analisar" : "A processar") : (ehAuto() ? "Identificar o serviço →" : T && !comFich() ? "Analisar →" : "Processar →")')
rep('    T ? h("p",{class:"note"}, "Assistente escolhido: "', '    ehAuto() ? h("p",{class:"note"}, notaAuto()) : T ? h("p",{class:"note"}, "Assistente escolhido: "')
rep('S.docs.push(f); } renderEntrada(); }', 'S.docs.push(f); } if (S.tri && !S.tri.final) S.tri = null; render(); }')
rep('function voltarDemo(){ P = DEMO_P; LINES = DEMO_LINES; S.lidos = []; S.status = ""; S.proc = S.procDemo || {decisoes:{}, campos:{}}; render(); }',
    'function voltarDemo(){ P = DEMO_P; LINES = DEMO_LINES; S.lidos = []; S.status = ""; S.proc = S.procDemo || {decisoes:{}, campos:{}}; S.assist = "proc"; S.cmd = "DAIN"; S.grupo = "Importação"; S.modo = "dain"; render(); }')

rep('gAberto ? h("div",{class:"opl", role:"group"', 'gAberto && gAberto[0] !== "Automático" ? h("div",{class:"opl", role:"group"')
# ---------- leitura reutilizável ----------
i0 = s.index('    let lim = {}; try { lim = await sampleFn.limits(); } catch(e){}\n')
i1 = s.index('S.naoLidas.push("parte final dos documentos (texto demasiado longo)"); }\n', i0) + len('S.naoLidas.push("parte final dos documentos (texto demasiado longo)"); }\n')
bloco = s[i0:i1]
s = s[:i0] + '    const LD = await lerDocs(opus); let corpus = LD.corpus; const lidos = LD.lidos;\n' + s[i1:]
corpo = "\n".join(l[2:] if l.startswith("  ") else l for l in bloco.rstrip("\n").split("\n"))
lerdocs = '''/* ---------- leitura dos documentos, guardada para não ler duas vezes (triagem e depois o serviço) ---------- */
const assinatura = () => S.docs.map(f => f.name+":"+f.size+":"+(f.lastModified||0)).join("|");
async function lerDocs(opus){
  const k = assinatura();
  if (S.leitura && S.leitura.sig === k){ S.naoLidas = S.leitura.naoLidas.slice(); setStatus("Documentos já lidos: reutilizo a leitura, sem custo extra."); return S.leitura; }
''' + corpo + '''
  S.leitura = {sig:k, corpus, lidos, naoLidas:S.naoLidas.slice()};
  return S.leitura;
}
'''
rep('async function processar(){\n  const T = ehDain() ? null : tarefaAtual();',
    lerdocs + 'async function processar(){\n  if (ehAuto()) return triar();\n  const T = ehDain() ? null : tarefaAtual();')
rep('exportTR:String(c.declaracao_exportacao||""), nDocs:S.docs.length, pesoEstimado:semPeso };',
    'exportTR:String(c.declaracao_exportacao||""), nDocs:S.docs.length, pesoEstimado:semPeso, em:new Date().toISOString(), triagem:S.tri && S.tri.final ? S.tri.id : "" };')
rep('    LINES = linhas; S.lidos = lidos; S.proc = {decisoes:{}, campos:{nrl:S.proc.campos.nrl||""}};',
    '    LINES = linhas; S.lidos = lidos; S.proc = {decisoes:{}, campos:{nrl:S.proc.campos.nrl||""}}; gravarProc();')

# ---------- cálculo por adição: preferência, direito específico e IVA lidos da pauta guardada ----------
rep('''  out.forEach((a,i) => { a.n = i+1; a.pref = P.atr ? "400" : "100"; const mt = a.pauta && /TPT\\s*([\\d,]+)\\s*%/.exec(a.pauta.direitos||""); a.taxa = P.atr ? 0 : (mt ? parseFloat(mt[1].replace(",","."))/100 : null); a.direitos = a.taxa ? r2(a.valor * a.taxa) : 0; a.vda = P.total ? r2(a.valor * vdaT / P.total) : 0; a.baseIva = r2(a.valor + a.vda + a.direitos); a.iva = r2(a.baseIva * 0.23); });''',
    r'''  const nr = x => parseFloat(String(x).replace(",","."));
  out.forEach((a,i) => { a.n = i+1;
    const d = (a.pauta && a.pauta.direitos) || "", mt = /TPT\s*([\d,]+)\s*%/.exec(d), me = /TPT\s*([\d,]+)\s*EUR\s*\/\s*100\s*kg/i.exec(d), mi = /IVA\s*([\d,]+)\s*%/.exec(d);
    /* A.TR: só dá a união aduaneira (400) se a pauta guardada tiver a linha da união aduaneira; sem pauta, fica 400 mas por confirmar */
    a.uad = !a.pauta || /uni[aã]o aduaneira|\bUAD\b/i.test(d); a.semUad = !!(P.atr && a.pauta && !a.uad); a.atrSemPauta = !!(P.atr && !a.pauta);
    a.prefAuto = P.atr && a.uad ? "400" : "100"; a.prefOp = S.proc.campos["pref_"+a.key] || ""; a.pref = a.prefOp || a.prefAuto;
    a.taxaEsp = me ? nr(me[1]) : null;
    a.taxa = a.pref === "400" ? 0 : (mt ? nr(mt[1])/100 : null);
    a.direitos = a.pref === "400" ? 0 : a.taxa ? r2(a.valor * a.taxa) : a.taxaEsp ? r2(a.liquida / 100 * a.taxaEsp) : 0;
    a.ivaDaPauta = !!mi; a.ivaTaxa = mi ? nr(mi[1])/100 : 0.23;
    a.vda = P.total ? r2(a.valor * vdaT / P.total) : 0; a.baseIva = r2(a.valor + a.vda + a.direitos); a.iva = r2(a.baseIva * a.ivaTaxa); });''')

# ---------- XML e avisos ----------
rep('if (ad.some(a => a.taxa === null)) av.push("Há adições sem taxa de direitos: consultar a pauta.");',
    r'''if (ad.some(a => a.taxa === null && a.taxaEsp === null)) av.push("Há adições sem taxa de direitos: consultar a pauta.");
  { const ls = f => ad.filter(f).map(a => a.n).join(", ");
    const su = ls(a => a.semUad && !a.prefOp); if (su) av.push("A.TR no processo, mas a pauta guardada não tem união aduaneira para as adições " + su + " (ex.: produtos agrícolas de base ou aço CECA): ficam com preferência 100 e a taxa de países terceiros. A preferência só com EUR.1 ou declaração de origem (Decisões n.º 1/98 e CECA).");
    const sp = ls(a => a.atrSemPauta && !a.prefOp); if (sp) av.push("A.TR aplicada às adições " + sp + " sem pauta consultada: confirmar que a união aduaneira cobre estas mercadorias (Decisão n.º 1/95).");
    const es = ls(a => a.taxaEsp !== null && a.taxa === null && a.pref !== "400"); if (es) av.push("Direito específico (EUR/100 kg) nas adições " + es + ": calculado sobre a massa líquida. Confirmar a massa líquida e a linha A00 do XML.");
    const ip = ls(a => !a.ivaDaPauta); if (ip) av.push("IVA a 23 % por defeito nas adições " + ip + ": a pauta guardada não indica a taxa (art. 18.º CIVA).");
    const ir = ls(a => a.ivaDaPauta && Math.abs(a.ivaTaxa - 0.23) > 1e-9); if (ir) av.push("IVA diferente de 23 % nas adições " + ir + ", lido na pauta guardada: confirmar a verba das Listas I/II do CIVA (art. 18.º CIVA).");
    const po = ls(a => a.prefOp); if (po) av.push("Preferência escolhida à mão nas adições " + po + ": confirmar a prova de origem ou de livre prática."); }''')
rep('seq("AdditionalProcedure",P.atr?["F16"]:[],', 'seq("AdditionalProcedure",a.pref==="400"?["F16"]:[],')
rep('dt(1,"A00",a.taxa||0,a.valor,a.direitos),dt(2,"B00",0.23,a.baseIva,a.iva)',
    '(a.taxaEsp !== null && a.taxa === null && a.pref !== "400" ? dt(1,"A00",a.taxaEsp,r2(a.liquida/100),a.direitos) : dt(1,"A00",a.taxa||0,a.valor,a.direitos)),dt(2,"B00",a.ivaTaxa,a.baseIva,a.iva)')
rep('["IVA 23 % (EUR)","i",14,E]', '["IVA (EUR)","i",14,E]')
rep('tile("IVA 23 %",eur(iva))', 'tile("IVA",eur(iva))')
rep('h("td",null,a.pref),',
    'h("td",null,h("select",{style:"width:auto", "aria-label":"Preferência da adição "+a.n, onchange:e=>campo("pref_"+a.key, e.target.value)}, [["","auto ("+a.prefAuto+")"],["100","100"],["300","300"],["400","400"]].map(o => h("option",{value:o[0], selected:a.prefOp===o[0]}, o[1])))),')

# ---------- auto-evolução ----------
rep('    repetidas.length ? h("p",{class:"note"},"Há 3 ou mais lições sobre: "',
    '    S.triagens.some(t => t.acerto === false) ? h("p",{class:"small muted"},"🧭 Triagem: "+S.triagens.filter(t => t.acerto === false).length+" correções do despachante já entram nas próximas escolhas do serviço.") : null,\n    repetidas.length ? h("p",{class:"note"},"Há 3 ou mais lições sobre: "')

# ---------- arranque: utilizador, processos e triagens ----------
rep('  try { mcpFn = await claude.use("mcp"); } catch(e){ mcpFn = null; }',
    '  try { mcpFn = await claude.use("mcp"); } catch(e){ mcpFn = null; }\n  try { S.userFn = await claude.use("user"); } catch(e){ S.userFn = null; }')
i0 = s.index('  db.doc("processos/"+P.id).onSnapshot(')
i1 = s.index('\n', i0)
s = s[:i0] + '''  db.collection("processos").onSnapshot(q => {
    S.processos = q.docs.map(x => Object.assign({id:x.id}, x.data())).sort((a,b)=>String(b.atualizado||b.em||"").localeCompare(String(a.atualizado||a.em||"")));
    const pr = d => ({decisoes:Object.assign({}, d && d.decisoes || {}), campos:Object.assign({}, d && d.campos || {})}), dm = S.processos.find(x => x.id === DEMO_P.id);
    if (ehDemo()) S.proc = pr(dm); else { S.procDemo = pr(dm); const cur = S.processos.find(x => x.id === P.id); if (cur) S.proc = pr(cur); }
    pronto(); render(); }, erro);
  db.collection("triagem").onSnapshot(q => { S.triagens = q.docs.map(x => Object.assign({id:x.id}, x.data())).sort((a,b)=>String(b.em||"").localeCompare(String(a.em||""))); render(); }, erro);''' + s[i1:]

# ---------- triagem automática ----------
TRI = open(sys.argv[2], encoding="utf-8").read()
rep('/* ---------- DAEX: Excel MOD-EXP-001', TRI + '\n/* ---------- DAEX: Excel MOD-EXP-001')

open(F, "w", encoding="utf-8").write(s)
print("ok", len(s))
