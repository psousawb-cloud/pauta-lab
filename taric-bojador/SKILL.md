---
name: taric-bojador
description: "Encontrar o código TARIC correto (10 dígitos) de cada mercadoria por origem, com as restrições e as suas condições, as menções/códigos de documento a declarar, a unidade suplementar, os códigos adicionais (TARIC e nacionais), os direitos, a preferência e o IVA, consultando a Pauta da AT e o TARIC, e gravar tudo na página Bojador 2 (coleção pauta), de onde saem a DAIN, o XML e o Excel. Usar quando escreverem /taric, \"qual é o TARIC certo\", \"que restrições/menções tem este código\", \"que certificados declaro\", \"consulta a pauta\", \"grava na página do Bojador\", ou quando a página mostrar \"Falta consultar a pauta\" ou adições sem TARIC confirmado. Serve para um código + origem, para uma descrição de produto ou para uma fatura inteira (incluindo GTIP turco de 12 dígitos), mesmo que não digam TARIC."
---

# 🧭 TARIC para o Bojador

**Objetivo:** para cada par *código + origem*, um registo completo e verificável na página **Bojador 2**, para que a DAIN, o XML (CC415A) e o Excel saiam certos sem o operador voltar a abrir a pauta.

💡 **Porquê esta skill existe:** a página lê a coleção `pauta` em direto, mas nenhum separador da página a preenche. Esta skill é o caminho para lá pôr o TARIC confirmado, as menções e os códigos adicionais. O formato exato que a página espera está em `references/pagina-bojador.md`. Se um campo não seguir esse formato, a página ignora-o sem avisar.

## 1. 📥 Entrada → pares código + origem
- **Código + origem:** usar tal como vêm.
- **Fatura:** uma linha por artigo. Agrupar por **NC8 + origem**, que é a chave que a página usa (`pauta/<NC8>_<ISO2>`). Verificar a origem linha a linha (nas e-Faturas turcas, pela nota MENŞE), e não pelo país do fornecedor.
- **GTIP turco ou HS estrangeiro:** só contam os 8 primeiros dígitos (regra decidida). Os dígitos 9–10 decidem-se na pauta, nunca a partir do código estrangeiro.
- **Só descrição:** classificar primeiro com a skill `classificacao-pautal` (/classificar), se estiver instalada. Se não estiver, aplicar as RGI por ordem, dizer qual delas decide e indicar o nível de confiança. Com dúvida razoável entre posições, propor IPV (art. 33.º CAU).
- **Dados que mudam o código ou as medidas** (fabricante para anti-dumping, prova de origem, destino Açores/Madeira, utilização final): pedir numa única pergunta, ou avançar com a hipótese escrita.
- **Regras do escritório:** ler a coleção `regras` da página (`db_list`) antes de decidir menções e códigos adicionais. Contêm decisões do Paulo, por exemplo R152/R153/3Y78 para máquinas e partes.

## 2. 🔎 Consultar a Pauta da AT (fonte principal)
URL de importação, por par e com a data de hoje (ou a data de aceitação prevista):
`https://aduaneiro.portaldasfinancas.gov.pt/pauta/pf/medidas/consulta/importacao?separador=2&cod=<10 dígitos>&pais=<ISO2>&data=AAAA-MM-DD`

- **Como ler:** com `web_fetch` do conector Parallel Search. Decisão do Paulo de 2026-12-01: uma consulta por par, pedida pelo operador, como se abrisse a ligação. Se o browser do utilizador estiver disponível, também serve.
- **Uma chamada só:** pôr todos os URLs na mesma chamada (aceita até 20). O plano gratuito do conector tem limite de chamadas.
- **O que vem na resposta:** os três separadores, Restrições, Direitos e IVA/IEC/ISV, mesmo com `separador=2`.
- **Se a resposta vier vazia ou com erro:** tentar uma vez o TARIC da UE (§4). Se também falhar, o par fica ❓ e **não se grava** (§7).
- **Como interpretar** as siglas, as colunas, as linhas "+" e as armadilhas da página: `references/ler-pauta-at.md`. Ler antes da primeira consulta.

## 3. 🔢 Escolher a subdivisão TARIC (dígitos 9–10)
- **Confirmar o código mostrado** na linha "Código Pautal" da resposta. Um código terminado em 00 que não é declarável mostra só a árvore, ou a página salta para a primeira subdivisão. Nunca aceitar essa subdivisão por arrasto. O "Aviso… apenas agregador" no fim de todas as respostas não é sinal (ver a referência).
- **Subdivisão específica só com prova:** só se a mercadoria cumprir a descrição *toda* e os documentos o provarem. Sem isso, usar a residual ("Outros", normalmente …90) e dizer porquê (regra decidida). O motivo é que uma subdivisão específica sem prova é o erro que dá cobrança a posteriori (art. 103.º CAU).
- **NC8 diferente da fatura:** se o NC8 correto não for o da fatura, avisar ❗. A linha do processo continua com o código antigo e a página não liga a chave nova até o operador o corrigir.

## 4. 🚫 Restrições, condições e menções
Para cada linha das Restrições, e para as linhas de Direitos com condições "+":

1. **Aplica-se a esta origem?** Ver a área geográfica e o `excl:`. Ignorar as linhas de outros países, mas dizer quais foram ignoradas. Em `restricoes` copiar o **nome da medida exatamente como a coluna Medida da AT o mostra**: IMPCTRL, CBAM, ICI 077, UNSUP, e também "Import control" quando é esse o texto da AT (é o caso do aço do Reg. (UE) 833/2014). Não traduzir, não trocar por outra sigla e não juntar bases legais ou notas, que vão para `condicoes`. A página, o Excel e as regras do escritório trabalham com os nomes da AT. ⚠️ IMPCTRL (Irão, Reg. (UE) 267/2012, menção Y069) e "Import control" (aço, Reg. (UE) 833/2014, menção Y824) são medidas diferentes: trocar uma pela outra leva o operador à menção errada.
2. **Que documentos aceita a condição?** A página da AT só mostra "+". Os códigos de documento e o que cada um quer dizer estão no TARIC:
   `https://ec.europa.eu/taxation_customs/dds2/taric/measures.jsp?Lang=en&SimDate=AAAAMMDD&Area=<ISO2>&Taric=<10 dígitos>&LangDescr=en&ExpandAll=true`
   Pôr todos os pares numa só chamada e **tentar uma única vez**. Na iteração de testes de 2026-12, o TARIC da Comissão nunca abriu pelo Parallel e cada nova tentativa custou minutos. Se falhar, passar logo a `https://www.tariffnumber.com/<ano>/<NC8>`, que lista os documentos e as notas de cada medida, também numa só chamada e marcado ⚠️ fonte secundária. As descrições dos códigos procuram-se com `web_search` (ex.: "Y069 TARIC certificate"). Nunca descrever um código de documento de memória.
3. **Que menção declarar?** A que os documentos do processo provam. Exemplo: em IMPCTRL (Reg. (UE) 267/2012), Y069 ("Goods not consigned from Iran") quando o transporte vem de outro país.
   - Se mais de uma for verdadeira, ver se há precedente nos registos da coleção `pauta` com a mesma sigla, para manter a coerência.
   - Se a escolha depender de um facto que não se tem (por exemplo, uma autorização), não a pôr em `mencoes`: listar as opções e marcar 🟡.
4. **Linhas nacionais (ICI xxx, com códigos Rxxx na coluna Adicional):** escolher o código adicional nacional pelas `regras` da página, depois de ler a descrição do Rxxx. Se não houver regra ou não se conseguir ler a descrição, **deixar `codAd` vazio**: a página avisa "ICI 077 sem codAd" e obriga o operador a decidir. Um precedente da coleção `pauta` entra só como proposta, na resposta e em `condicoes`, nunca em `codAd`. O motivo: a página não mostra `estado`, por isso um Rxxx por hipótese em `codAd` iria para o XML como se estivesse confirmado.
5. **UNSUP:** juntar `UNSUP` às restrições e guardar a unidade (`p/st`, `l`, `m²`…). A página usa a quantidade da fatura como unidade suplementar, por isso avisar ❗ quando a unidade não for p/st.
6. **Ferro e aço (cap. 72/73):** a página exige uma menção do Reg. (UE) 833/2014 e uma da CBAM. Indicar quais se aplicam (Y137 de minimis até 50 t/ano, Y128 conta CBAM, Y238 pedido pendente, …), conforme o que o importador tiver.
7. **Anti-dumping/compensatórios:** o código adicional TARIC depende do fabricante. Pedir o nome exato. A página ainda não leva códigos adicionais TARIC para o XML: guardá-lo em `codAdTaric` e avisar ❗.

## 5. 💶 Direitos, preferência e IVA
- **TPT:** a taxa e a base legal exatamente como a pauta as mostra. Linhas a 0 % com condições (SUSSH, AIRWO) **não** substituem a TPT, salvo se a condição estiver cumprida e documentada.
- **Direitos específicos ou mistos** (EUR/100 kg, EUR/hl, componente agrícola, preço de entrada): escrever como a pauta mostra, por exemplo `TPT 124,50 EUR/100 kg`. Avisar ❗ que a página só calcula taxas em percentagem (`TPT x %`): a adição vai aparecer "sem taxa" e o direito calcula-se à mão, com a massa líquida.
- **Preferência / UAD (Turquia):** só com prova. Escrever a taxa e a prova exigida.
  - **A A.TR prova a livre prática na Turquia, não a origem** (Decisão n.º 1/95 do Conselho de Associação CE-Turquia). Mercadoria de outra origem (ex.: CN) em livre prática na Turquia também tem 0 % com A.TR. Seguir a regra `atr-origem-cn` da página, se existir.
  - **Linhas de origem não turca com A.TR:** mandar confirmar na declaração de exportação turca que a linha não saiu em regime 3151 (reexportação após aperfeiçoamento ativo). Nesse regime a mercadoria não está em livre prática e paga a TPT.
  - **A A.TR não serve para produtos agrícolas de base** (cap. 1–24, regime preferencial agrícola UE-Turquia, com EUR.1) **nem para os siderúrgicos do acordo CECA** (sobretudo cap. 72, com EUR.1). Nesses casos dizer que prova serve, se houver preferência, e não escrever "união aduaneira TR 0 %" em `direitos`.
  - ❗ **A página aplica a A.TR ao processo inteiro:** com A.TR marcada, todas as adições levam preferência 400 e 0 %. Se alguma linha não tiver direito à união aduaneira (agrícola, CECA, regime 3151), avisar que essa adição tem de ser corrigida à mão na declaração.
- **Outros acordos:** EUR.1, EUR-MED ou declaração de origem, conforme o acordo indicado na linha PREF.
- **IVA:** ler a tabela do IVA da pauta para o destino (Continente, Açores, Madeira). Se a pauta mostrar uma taxa reduzida ou intermédia para o código, dizer qual e o código adicional associado, e explicar de que depende. O código adicional só vai para `codAd` quando a mercadoria cumpre a verba (Listas I/II do CIVA). Sem essa confirmação, usar a taxa normal e marcar 🟡. Base: art. 18.º CIVA.
  - ❗ **A página calcula sempre o IVA a 23 %** (taxa fixa no código). Se a taxa certa for outra (6 % do azeite, 13 %, Açores, Madeira), avisar que o IVA dessa adição tem de ser corrigido à mão.

## 6. 🧱 Construir e validar o registo
- **Formato:** uma entrada por chave, no formato de `references/pagina-bojador.md`. Os campos lidos pela página são `taric`, `restricoes`, `direitos`, `mencoes`, `codAd` e `data`. Os campos de auditoria são `designacao`, `unidadeSupl`, `condicoes`, `codAdTaric`, `fontes`, `estado` e `gravadoPor`.
- **Validar:** guardar os registos num JSON e correr `python3 -I <pasta da skill>/scripts/validar_registo.py <ficheiro.json>`. Só gravar se não houver ❌. O validador aplica as mesmas expressões regulares que a página usa.

## 7. 💾 Gravar na página Bojador 2
- **Página:** slug `3713df00-9a82-483b-aaaf-f32922e96422`. Se não for encontrada, procurar com `list_artifacts` "Bojador" e perguntar qual usar.
- **Ler antes de gravar:** `db_get pauta/<chave>`.
  - Não existe → `db_write`.
  - Existe e é igual → não fazer nada.
  - Existe e é diferente → mostrar a diferença campo a campo e **perguntar antes de substituir**, porque o operador pode tê-lo corrigido.
- **Nunca gravar um `taric` não confirmado na pauta.** Com 10 dígitos, a página marca a adição como "TARIC confirmado" e deixa de pedir a consulta. Par ❓ = não gravar e dizer porquê.
- **Modo teste:** se o pedido disser "sem gravar", "teste" ou "simulação", não usar `db_write`. Entregar o ficheiro JSON com os registos que seriam gravados.
- **Depois de gravar:** a página atualiza-se sozinha. Dizer as chaves gravadas e que a estação "Pauta: X de Y" passa a contá-las.

## 8. 📤 Resposta no chat (PT-PT, formato visual)
Um bloco por par, por esta ordem:

```
### 📦 6109 10 00 90 · origem CN · 🟡
Camisolas interiores de malha de algodão → "Outros" (não são T-shirts da subdivisão 10; confirmar pela ficha)

| Bloco | Resultado | Base legal |
|---|---|---|
| 🔢 TARIC | 6109 10 00 90 | Reg. (CEE) 2658/87; art. 56.º e 57.º CAU |
| 🚫 Restrições | UNSUP (unidade suplementar p/st) | Reg. (CEE) 2658/87 |
| 🏷️ Menções a declarar | nenhuma exigida para CN | |
| 📏 Unidade suplementar | p/st = n.º de peças ❗ confirmar a quantidade da fatura | Reg. (CEE) 2658/87 |
| 🔣 Códigos adicionais | nenhum | |
| 💶 Direitos | TPT 12 % (SUSSH 0 % só com a condição cumprida) | Reg. (CE) 1734/96 |
| 🤝 Preferência | não há acordo com CN | |
| 🧾 IVA | 23 % (Continente) | art. 18.º CIVA |
| 💾 Página | gravado em pauta/61091000_CN | |
```

- **Depois da tabela:** ❗ o que o operador tem de confirmar e 👤 os documentos a pedir ao cliente.
- **Semáforo por par:** 🟢 tudo confirmado na fonte · 🟡 há escolha ou dado por confirmar · 🔴 falta informação que bloqueia a declaração.
- **Base legal:** converter a abreviatura da pauta.
  - `R 2261/98` → Reg. (CE) n.º 2261/98.
  - `R 267/12` → Reg. (UE) n.º 267/2012.
  - Até 1992 é (CEE), de 1993 a novembro de 2009 é (CE), a partir de dezembro de 2009 é (UE).
  - Na dúvida, manter a forma da pauta.
- **Última linha:** "Pauta AT consultada em AAAA-MM-DD; confirmar à data de aceitação. A classificação final é da responsabilidade do declarante."

## ⚠️ O que nunca fazer
- Inventar taxas, códigos de documento, códigos adicionais ou números de contingente. Sem fonte, fica ❓.
- Usar medidas de outra origem, ou deduzir "sem restrições" de um separador vazio sem origem escolhida.
- Gravar por cima de um registo diferente sem perguntar, ou gravar um TARIC não confirmado.
- Pôr em `codAd` ou `mencoes` um código escolhido por hipótese. A página não mostra o `estado` e leva-o ao XML como certo: deixar vazio e propor na resposta.
