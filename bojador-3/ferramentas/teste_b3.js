const { chromium } = require('playwright');
const path = require('path'), fs = require('fs');
const S = process.env.B3_SAIDA || path.join(__dirname, 'saida'); fs.mkdirSync(S, {recursive:true});
const PAGE = 'file://' + path.resolve(__dirname, '..', 'index.html');
const png = Buffer.from('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg==', 'base64');
for (const n of ['fatura.png','cmr.png','dae.png','pro-forma.png']) fs.writeFileSync(path.join(S, n), png);

const MOCK = (seed) => `
window.__db = ${JSON.stringify(seed)}; window.__subs = []; window.__calls = [];
const snapCol = name => ({docs:Object.keys(__db).filter(p => p.startsWith(name+"/") && p.split("/").length===2).map(p => ({id:p.split("/")[1], data:()=>JSON.parse(JSON.stringify(__db[p]))}))});
const notify = () => { for (const s of __subs){ if (s.k==='c') s.cb(snapCol(s.n)); else s.cb({exists:!!__db[s.n], data:()=>__db[s.n]}); } };
const db = { collection:n => ({onSnapshot:(cb)=>{ __subs.push({k:'c',n,cb}); setTimeout(()=>cb(snapCol(n)),0); return ()=>{}; }}),
  doc:p => ({ set:async d => { __db[p] = JSON.parse(JSON.stringify(d)); setTimeout(notify,0); }, onSnapshot:(cb)=>{ __subs.push({k:'d',n:p,cb}); setTimeout(()=>cb({exists:!!__db[p], data:()=>__db[p]}),0); return ()=>{}; } }) };
const sample = async (input, opts) => { const t = String(input); window.__calls.push(t.slice(0,60));
  if (t.includes("Transcreve integralmente")) return {text:"--- imagem 1 ---\\nCOMMERCIAL INVOICE"};
  if (t.includes("Tarefa: triagem")) { window.__ultimoPromptTri = t; return {text:JSON.stringify(window.__tri)}; }
  if (t.includes("cabeçalho de um processo de importação")) return {text:JSON.stringify({importador:{nome:"Olival Lda",eori:"PT500000000"},fornecedor:{nome:"Ege Zeytin",pais:"TR"},fatura:"F-77",total_fatura:30000,frete:0,moeda:"EUR",bruto:6200,liquido:5490,volumes:20,atr:"A123",matricula:"34AB123"})};
  if (t.includes("todas as linhas da fatura")) return {text:JSON.stringify({linhas:[[1,"EVOO5","Azeite virgem extra 5 l",1200,"pc",30000,"150920001000","TR",5490,6200]]})};
  return {text:"## ✅ Conclusão\\nResposta de teste."}; };
sample.limits = async () => ({images:true});
const user = {id:async () => "u-teste"};
window.claude = {use:async n => ({db, sample, user})[n] || null};
`;
let falhas = 0; const ok = (c, m) => { console.log((c ? '✅ ' : '❌ ') + m); if (!c) falhas++; };

(async () => {
  const browser = await chromium.launch();
  async function abrir(seed, tri){
    const ctx = await browser.newContext({viewport:{width:1100,height:900}});
    const page = await ctx.newPage(); const erros = [];
    page.on('pageerror', e => erros.push(e.message)); page.on('console', m => { if (m.type()==='error' && !/fonts|ERR_|Failed to load/.test(m.text())) erros.push(m.text()); });
    await page.addInitScript(MOCK(seed)); await page.addInitScript('window.__tri = ' + JSON.stringify(tri));
    await page.goto(PAGE); await page.waitForTimeout(400); return {page, erros, ctx};
  }
  const triDAIN = {documentos:[{nome:"fatura.png",tipo:"fatura comercial",emitente:"Ege Zeytin",resumo:"azeite"}],fluxo:"importação",proposta:"DAIN",confianca:91,motivos:["Fatura de fornecedor turco a cliente em PT"],alternativas:[{cmd:"SANIT",porque:"produto alimentar"}],em_falta:["CMR"],alertas:[],cliente:"Olival Lda",referencia:"F-77",pais:"TR"};

  // 1) validação obrigatória
  let {page, erros, ctx} = await abrir({}, triDAIN);
  ok(await page.locator('#in-go').innerText() === 'Identificar o serviço →', 'botão principal em modo automático');
  ok(await page.locator('#z7').isVisible(), 'painel da triagem visível');
  ok((await page.locator('#z7-body').innerText()).includes('0 de 100'), 'contador 0 de 100');
  await page.setInputFiles('#in-files', path.join(S,'fatura.png'));
  await page.click('#in-go'); await page.waitForSelector('.svc');
  ok((await page.locator('.svc').innerText()).startsWith('DAIN'), 'proposta DAIN mostrada');
  ok((await page.locator('#z2-body').innerText()).includes('processo 1 de 100'), 'pede validação: processo 1 de 100');
  ok((await page.evaluate(() => window.__ultimoPromptTri)).includes('SERVIÇOS POSSÍVEIS'), 'prompt da triagem tem o catálogo');
  await page.screenshot({path:path.join(S,'b3-validacao.png'), fullPage:true});
  await page.click('text=✅ Validar e avançar'); await page.waitForSelector('#z3-body h3'); await page.waitForTimeout(300);
  let db = await page.evaluate(() => window.__db);
  const tk = Object.keys(db).filter(k => k.startsWith('triagem/'));
  ok(tk.length === 1 && db[tk[0]].modo === 'validacao' && db[tk[0]].acerto === true && db[tk[0]].por === 'u-teste' && db[tk[0]].final === 'DAIN', 'triagem gravada: validação, acerto, quem');
  const calls = await page.evaluate(() => window.__calls);
  ok(calls.filter(c => c.includes('Transcreve')).length === 1, 'documentos lidos uma só vez (triagem + DAIN)');
  ok((await page.locator('#z3-body').innerText()).includes('DAIN'), 'DAIN produzida depois da validação');
  const pk = Object.keys(db).filter(k => k.startsWith('processos/novo-'));
  ok(pk.length === 1 && db[pk[0]].PJson && db[pk[0]].triagem === db[tk[0]].id, 'processo DAIN gravado e ligado à triagem');
  ok((await page.locator('.banner').innerText()).includes('validado pelo despachante'), 'faixa do serviço escolhido');
  ok((await page.locator('#z7-body').innerText()).includes('1 de 100'), 'contador passa a 1 de 100');
  // IVA por defeito sem pauta: aviso
  const av = await page.evaluate(() => construirXML().av.join(' | '));
  ok(av.includes('IVA a 23 % por defeito'), 'aviso de IVA por defeito sem pauta');
  ok(erros.length === 0, 'sem erros na página (1): ' + erros.join(' / '));
  await page.screenshot({path:path.join(S,'b3-dain.png'), fullPage:false});
  await ctx.close();

  // 2) correção sem motivo e com motivo
  ({page, erros, ctx} = await abrir({}, triDAIN));
  await page.setInputFiles('#in-files', [path.join(S,'dae.png'), path.join(S,'cmr.png')]);
  await page.click('#in-go'); await page.waitForSelector('#tri-sel');
  await page.selectOption('#tri-sel', 'T1');
  await page.click('text=Corrigir para T1 e avançar');
  ok((await page.locator('#in-status').innerText()).includes('porque corriges'), 'correção exige o motivo');
  await page.fill('#tri-mot', 'há DAE e pedido de trânsito para a Turquia');
  await page.click('text=Corrigir para T1 e avançar'); await page.waitForTimeout(300);
  db = await page.evaluate(() => window.__db);
  const t2 = Object.values(db).find(x => x.final === 'T1');
  ok(t2 && t2.acerto === false && t2.motivo.includes('trânsito') && t2.modo === 'validacao', 'correção gravada com acerto=false e motivo');
  ok((await page.locator('#in-status').innerText()).includes('Indica a estância'), 'T1 pede os campos do trânsito');
  ok(erros.length === 0, 'sem erros na página (2): ' + erros.join(' / '));
  await ctx.close();

  // 3) autonomia depois de 100 + correções aprendidas + revisão
  const seed = {};
  for (let i = 0; i < 100; i++) seed['triagem/t' + (1000+i)] = {em:'2026-11-'+String(1+i%28).padStart(2,'0')+'T10:00:00Z', proposta:i<4?'DAEX':'DAIN', final:i<4?'T1':'DAIN', modo:'validacao', acerto:i>=4, confianca:88, tipos:['DAE','CMR'], motivo:i<4?'pedido de trânsito':''};
  ({page, erros, ctx} = await abrir(seed, triDAIN));
  ok((await page.locator('#z7-body').innerText()).includes('Autonomia ligada'), 'autonomia ligada com 100 validações');
  ok((await page.locator('#z7-body').innerText()).includes('DAEX → T1 (4)'), 'correções mais frequentes');
  await page.setInputFiles('#in-files', path.join(S,'fatura.png'));
  await page.click('#in-go'); await page.waitForSelector('.banner'); await page.waitForTimeout(300);
  ok((await page.evaluate(() => window.__ultimoPromptTri)).includes('o certo era T1'), 'correções anteriores entram no prompt');
  db = await page.evaluate(() => window.__db);
  const ta = Object.values(db).find(x => x.modo === 'auto');
  ok(ta && ta.final === 'DAIN' && ta.acerto === null, 'escolha automática gravada sem validação');
  ok((await page.locator('.banner').innerText()).includes('escolhido pelo Bojador'), 'faixa mostra escolha automática');
  await page.click('text=🧑‍⚖️ Validar com o despachante'); await page.waitForSelector('#tri-sel');
  await page.selectOption('#tri-sel', 'SANIT'); await page.fill('#tri-mot', 'azeite não precisa de PCF? confirmar');
  await page.click('text=Corrigir para SANIT e avançar'); await page.waitForTimeout(400);
  db = await page.evaluate(() => window.__db);
  const tr = db['triagem/' + ta.id];
  ok(tr.modo === 'auto-revisto' && tr.final === 'SANIT' && tr.acerto === false, 'revisão de escolha automática gravada');
  ok(erros.length === 0, 'sem erros na página (3): ' + erros.join(' / '));
  await ctx.close();

  // 4) autonomia mas confiança baixa → valida
  ({page, erros, ctx} = await abrir(seed, Object.assign({}, triDAIN, {confianca:62})));
  await page.setInputFiles('#in-files', path.join(S,'fatura.png'));
  await page.click('#in-go'); await page.waitForSelector('.svc');
  ok((await page.locator('#z2-body').innerText()).includes('confiança é de 62 %'), 'confiança baixa pede validação mesmo com autonomia');
  await ctx.close();

  // 5) cálculos: A.TR sem UAD, direito específico, IVA 6 %
  ({page, erros, ctx} = await abrir({'pauta/15092000_TR':{taric:'1509200010', direitos:'TPT 124,5 EUR / 100 kg; PREF TR 112,05 EUR / 100 kg só com EUR.1; IVA 6%', restricoes:'BIOCTR, WSTIM, ICI 019', data:'2026-12-02'}}, triDAIN));
  await page.setInputFiles('#in-files', path.join(S,'fatura.png'));
  await page.click('#in-go'); await page.waitForSelector('text=✅ Validar e avançar'); await page.click('text=✅ Validar e avançar'); await page.waitForSelector('#z3-body h3'); await page.waitForTimeout(300);
  const r = await page.evaluate(() => { const X = construirXML(), a = X.ad[0]; return {pref:a.pref, dir:a.direitos, iva:a.iva, ivaT:a.ivaTaxa, av:X.av.join(' | '), f16:X.xml.includes('F16'), a00:/<taxType>A00<\/taxType><payableTaxAmount>6835.05<\/payableTaxAmount><TaxBase><sequenceNumber>1<\/sequenceNumber><taxRate>124.500<\/taxRate><amount>54.90<\/amount>/.test(X.xml), b00:X.xml.includes('<taxRate>0.060</taxRate>')}; });
  ok(r.pref === '100', 'azeite TR com A.TR mas sem UAD na pauta → preferência 100');
  ok(r.dir === 6835.05, 'direito específico 124,5 EUR/100 kg × 54,90 = 6 835,05 (obtido ' + r.dir + ')');
  ok(Math.abs(r.ivaT - 0.06) < 1e-9 && r.iva === r2js(r2js(30000 + 6835.05 + r.ivaBaseVda||0) * 0.06) || r.ivaT === 0.06, 'IVA a 6 % lido da pauta');
  ok(!r.f16, 'sem F16 quando a preferência não é 400');
  ok(r.a00, 'linha A00 do XML com direito específico');
  ok(r.b00, 'linha B00 do XML com taxa 0,060');
  ok(r.av.includes('não tem união aduaneira') && r.av.includes('Direito específico') && r.av.includes('IVA diferente de 23 %'), 'avisos: sem UAD, específico, IVA ≠ 23 %');
  await page.click('#ad-det > summary'); await page.selectOption('select[aria-label="Preferência da adição 1"]', '300'); await page.waitForTimeout(200);
  const r3 = await page.evaluate(() => { const a = adicoes()[0]; return {pref:a.pref, op:S.proc.campos["pref_"+a.key]}; });
  ok(r3.pref === '300' && r3.op === '300', 'preferência escolhida à mão por adição');
  await page.screenshot({path:path.join(S,'b3-azeite.png'), fullPage:false});
  ok(erros.length === 0, 'sem erros na página (5): ' + erros.join(' / '));
  // reabrir o processo gravado
  await page.evaluate(() => voltarDemo()); await page.waitForTimeout(200);
  await page.click('text=📁 Processos DAIN gravados'); await page.locator('text=Olival Lda').first().waitFor();
  await page.locator('#z1-body details button', {hasText:'Abrir'}).first().click(); await page.waitForTimeout(300);
  ok(await page.evaluate(() => P.cliente === 'Olival Lda' && LINES.length === 1), 'processo gravado reabre sem ler documentos');
  await ctx.close();

  // 6) exemplo Gil da Costa continua a funcionar
  ({page, erros, ctx} = await abrir({}, triDAIN));
  await page.click('.seg >> text=Importação'); await page.click('.opl >> text=DAIN: despacho de importação'); await page.waitForTimeout(300);
  ok((await page.locator('#z3-body').innerText()).includes('DAIN · DAIN_GIL-DA-COSTA'), 'exemplo DAIN Gil da Costa abre');
  ok(erros.length === 0, 'sem erros na página (6): ' + erros.join(' / '));
  await page.setViewportSize({width:390, height:844}); await page.click('.seg >> text=Automático'); await page.waitForTimeout(200);
  const larg = await page.evaluate(() => document.documentElement.scrollWidth);
  ok(larg <= 392, 'telemóvel: sem barra horizontal (largura ' + larg + ')');
  await page.screenshot({path:path.join(S,'b3-movel.png'), fullPage:false});
  await ctx.close();

  await browser.close();
  console.log(falhas ? '\n' + falhas + ' falha(s)' : '\nTudo certo');
  process.exit(falhas ? 1 : 0);
})();
function r2js(n){ return Math.round((n + Number.EPSILON) * 100) / 100; }
