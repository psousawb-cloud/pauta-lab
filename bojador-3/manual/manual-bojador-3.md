# 🧭 Manual do Bojador 3.0

**Agente aduaneiro de apoio aos operadores económicos de importação e exportação**

Versão 3.0 · 2 de dezembro de 2026 · Para despachantes oficiais e operadores do escritório

---

## 📑 Índice

1. [O que é o Bojador 3.0](#1-o-que-é-o-bojador-30)
2. [Antes de começar](#2-antes-de-começar)
3. [O ecrã](#3-o-ecrã)
4. [Fluxo recomendado: modo Automático](#4-fluxo-recomendado-modo-automático)
5. [Os serviços do separador Processos](#5-os-serviços-do-separador-processos)
6. [DAIN: despacho de importação](#6-dain-despacho-de-importação)
7. [DAEX, A.TR e certificado de origem](#7-daex-atr-e-certificado-de-origem)
8. [Trânsito T1 e T2](#8-trânsito-t1-e-t2)
9. [Análises e pareceres](#9-análises-e-pareceres)
10. [Os outros separadores](#10-os-outros-separadores)
11. [XML emitidos e correções](#11-xml-emitidos-e-correções)
12. [Auto-evolução: lições e regras](#12-auto-evolução-lições-e-regras)
13. [Onde ficam os dados](#13-onde-ficam-os-dados)
14. [Limitações da versão 3.0](#14-limitações-da-versão-30)
15. [Lista de verificação antes de submeter](#15-lista-de-verificação-antes-de-submeter)
16. [Resolução de problemas](#16-resolução-de-problemas)
17. [Glossário](#17-glossário)
18. [Bases legais](#18-bases-legais)
19. [Histórico de versões](#19-histórico-de-versões)

---

## 1. O que é o Bojador 3.0

💡 O Bojador é uma página de trabalho para o escritório de despacho. Largas os documentos de um
processo (fatura, CMR, T1, DAE, A.TR…) e o Bojador:

- 🧭 **identifica o serviço** de que o processo precisa (DAIN, DAEX, T1, A.TR, análise…);
- 📄 **lê os documentos** e extrai os dados;
- 🧮 **calcula** direitos, IVA e optativas;
- 📦 **prepara os ficheiros**: Excel, XML para o portal da AT e para o STADA, Word e PDF da A.TR;
- 🚦 **assinala o que tens de confirmar** antes de submeter.

### 🆕 O que muda em relação ao Bojador 2

| Novidade | O que faz |
|---|---|
| 🧭 Triagem automática | O Bojador lê os documentos e escolhe o serviço. O despachante valida os primeiros 100 processos. |
| 🌱 Aprende com as correções | Cada correção do despachante à escolha do serviço entra nas triagens seguintes. |
| 💶 IVA por adição | A taxa de IVA vem da pauta guardada (6 %, 13 % ou 23 %), e já não é sempre 23 %. |
| 🤝 Preferência por adição | A preferência 400 (união aduaneira com a Turquia) só se aplica às adições que a pauta cobre. Agrícolas e aço CECA ficam com a 100. |
| ⚖️ Direitos específicos | Calcula direitos em EUR por 100 kg sobre a massa líquida. |
| 💾 Processos gravados | Todos os DAIN ficam gravados e reabrem-se sem voltar a ler os documentos. |

### ❗ Regra de ouro

> O Bojador prepara **rascunhos**. A decisão e a responsabilidade pela declaração são do declarante
> e do seu representante (art. 15.º, n.º 2, e art. 18.º do Código Aduaneiro da União, CAU).
> Confere sempre antes de submeter.

---

## 2. Antes de começar

### 🔐 Acesso

- Abre a página do **Bojador 3** no Claude, com a tua conta.
- No canto superior direito, confirma que aparece **«Gravação ligada»**.
  - Se aparecer **«Sem gravação nesta vista»**, a página funciona, mas não grava processos, pauta,
    lições nem triagens. Abre a página a partir da tua conta.
- Na primeira utilização, o Claude pede autorização para:
  - ler os documentos;
  - pesquisar na web (nos assistentes que a usam);
  - descarregar ficheiros.

  Aceita os três pedidos.

### 🤖 Modelo

No canto superior direito escolhes o modelo:

| Modelo | Quando usar |
|---|---|
| **Opus 5.5** (por defeito) | Processos com muitos documentos, classificação difícil, pareceres |
| **Fable 5.2** | Alternativa |

A escolha fica guardada no teu navegador.

### 📎 Documentos aceites

- **Formatos:** PDF, PNG, JPG, JPEG e WEBP.
- **Tamanho:** até 50 MB por ficheiro. Um ficheiro maior é ignorado e a página avisa.
- **PDF digitalizado:** é lido como imagem. Quanto melhor a digitalização, melhor a leitura.

---

## 3. O ecrã

### 🗂️ Separadores (no topo)

| Separador | Para quê |
|---|---|
| 📦 **Processos** | O separador principal: triagem automática e todos os serviços de despacho e análise |
| 🧭 **Classify** | Classificação pautal com as RGI |
| 🛡️ **Medidas TARIC** | Direitos, preferências, anti-dumping, CBAM, restrições e IVA |
| 🚫 **Sanções** | Triagem de risco de sanções (UE, Reino Unido e EUA) |
| ✉️ **Comunicação** | Melhorar um email ou ofício |
| 🪪 **Validar operador** | NIF-IVA no VIES e EORI, consultados em direto |
| 📡 **Radar** | Novidades regulamentares do dia |

### 🧱 Zonas da página

| Zona | Nome | O que mostra |
|:-:|---|---|
| 1 | **Entrada** | Escolha do serviço, documentos, notas e o botão para avançar |
| 2 | **Processamento** | Proposta da triagem, ou o estado do processo (leitura, adições, pauta, decisões, verificação) |
| 3 | **Saída** | Resultado: Excel, XML, Word e PDF, ou a resposta escrita |
| ? | **Dúvidas e observações** | O que o operador tem de decidir ou confirmar |
| ⚑ | **Triagem automática** | Contador dos 100, taxa de acerto, correções frequentes e últimas triagens |
| ↺ | **XML emitidos e correções** | Os XML emitidos, prontos a corrigir quando o portal os rejeita |
| ↻ | **Auto-evolução** | As tuas correções, guardadas como lições |

---

## 4. Fluxo recomendado: modo Automático

![Triagem automática: proposta de serviço à espera da validação do despachante](img/triagem-validacao.png)

*Exemplo com dados fictícios: o Bojador propõe a DAIN com 91 % de confiança e espera pela validação.*

### 👣 Passo a passo

1. Em **Processos**, escolhe **Automático**. É a opção que vem selecionada ao abrir a página.
2. **Larga todos os documentos do processo** na Entrada: arrasta-os ou clica para os escolher.
3. Se quiseres, escreve **notas** para o Bojador: o cliente, a urgência, o que pretendes.
4. Carrega em **«Identificar o serviço →»**.
5. O Bojador lê os documentos e mostra, na zona 2:
   - 🎯 o **serviço proposto** e a **confiança** (0 a 100 %);
   - 💬 o **porquê** da escolha;
   - 📄 os **documentos identificados**: tipo, emitente e resumo de cada um;
   - 🔀 as **alternativas** possíveis;
   - 📋 o que está **em falta** (ex.: CMR);
   - ⚠️ os **alertas** (🔴 impede, 🟡 a confirmar).
6. O despachante decide:
   - ✅ **«Validar e avançar»**: aceita a proposta;
   - ✏️ escolhe outro serviço em **«Serviço a usar»**, escreve **porque corrige** (obrigatório) e
     carrega em **«Corrigir para … e avançar»**;
   - **«Descartar»**: anula a proposta.
7. O Bojador passa ao serviço escolhido **sem voltar a ler os documentos**.

> 🚚 **Trânsitos:** se o serviço for T1 ou T2, a página pede primeiro as estâncias, o NRL, a matrícula
> e a nacionalidade (ver [secção 8](#8-trânsito-t1-e-t2)). Depois carregas em **Processar**.

### 🧑‍⚖️ A regra dos 100 processos

| Fase | O que acontece |
|---|---|
| **Processos 1 a 100** | O despachante **valida sempre** a escolha. O painel mostra «Validação obrigatória: processo n de 100». |
| **A partir do processo 101** | O Bojador **escolhe sozinho** e avança. |

Mesmo depois dos 100, o Bojador **volta a pedir a validação** quando:

- 🔻 a confiança fica **abaixo de 75 %**;
- 🔴 há um **alerta vermelho**;
- ❓ não consegue propor um serviço da lista;
- ☑️ está ligada a opção **«Pedir sempre a validação do despachante, também depois dos 100»**,
  no painel da Triagem.

### 🛟 Validar ou rever a qualquer momento

Na Entrada aparece sempre a faixa **«🧭 Serviço: …»**, com o estado da escolha:

- escolhido pelo Bojador;
- validado pelo despachante;
- corrigido pelo despachante;
- revisto pelo despachante.

O botão nessa faixa, **«🧑‍⚖️ Validar com o despachante»** ou **«Rever a escolha»**, reabre a proposta
para confirmar ou corrigir. Uma revisão de uma escolha automática **conta para a taxa de acerto**,
mas **não conta para os 100**.

### 📊 O painel da Triagem (zona ⚑)

- **Contador:** quantos processos já foram validados, de 100.
- **Acerto:** percentagem das escolhas confirmadas sem correção.
- **Correções mais frequentes:** por exemplo «DAEX → T1 (3)».
- **Últimas 12 triagens:** data, proposta, serviço final (✅ validado, ✏️ corrigido), confiança e
  quem decidiu.

> 🌱 **O Bojador aprende:** as últimas 30 correções seguem com cada nova triagem. Um motivo claro
> («há pedido de trânsito para a Turquia no email do cliente») ensina mais do que «estava errado».

> 👥 **O contador é do escritório:** todas as validações, de todos os utilizadores, contam para os 100.

---

## 5. Os serviços do separador Processos

Também podes **escolher o serviço à mão**, sem triagem: abre a área (Importação, Exportação…) e
carrega no serviço.

| Área | Serviço | O que faz | Saída |
|---|---|---|---|
| 🧭 Automático | **Automático** | Lê os documentos e escolhe o serviço | Proposta para validar |
| 📥 Importação | **DAIN** | Despacho de importação | Excel + XML CC415A |
| | **SANIT** | Importação com controlo sanitário no PCF (CHED-P, atestado privado, T1) | Análise |
| 📤 Exportação | **DAEX** | Declaração de exportação | Excel + XML PT515C |
| | **A.TR** | Certificado de circulação para a Turquia | Word + PDF |
| | **COO** | Certificado de origem não preferencial (Câmara de Comércio) | Análise |
| 🚚 Trânsito | **T1** | Trânsito externo | XML CC015C |
| | **T2** | Trânsito interno (mercadoria com estatuto UE) | XML CC015C |
| | **VALT1** | Conferir um T1 ou T2 recebido | Análise |
| 🔎 Análise | **CLASS** | Classificação pautal | Análise |
| | **MED** | Medidas TARIC | Análise |
| | **ORIG** | Origem preferencial e prova de origem | Análise |
| | **VALOR** | Valor aduaneiro | Análise |
| | **CONF** | Conformidade (só verificar, sem preparar declaração) | Análise |
| | **OPER** | Validar NIF-IVA e EORI | Análise |
| | **SEG** | Segunda opinião sobre uma decisão já tomada | Análise |
| | **ESTUDO** | Estudo aduaneiro para o cliente, numa página | Análise |
| | **FICHA** | Ficha de cliente | Análise |
| ⚖️ Regularização e regimes | **REEMB** | Retificação, anulação ou reembolso | Análise |
| | **REGIMES** | Escolher o regime especial adequado | Análise |
| | **AA-AUTO** | Aperfeiçoamento ativo de automóveis (reparação e reexportação) | Análise |
| | **AA-GERAL** | Aperfeiçoamento ativo de outras mercadorias | Análise |
| | **AP-GERAL** | Aperfeiçoamento passivo | Análise |
| | **NT** | Nota técnica ou resposta à AT | Análise |

---

## 6. DAIN: despacho de importação

### 📥 Documentos

Ponto de partida habitual:

- a fatura do fornecedor;
- o CMR, BL ou AWB;
- o T1 de chegada (MRN);
- o título de depósito temporário;
- a prova de origem ou de livre prática (A.TR, EUR.1);
- quando existir, a declaração de exportação do país de expedição.

### ⚙️ O que o Bojador faz

1. **Lê** o cabeçalho do processo: importador, fornecedor, T1 e prazo, fatura, frete, massas, volumes,
   Incoterm, matrícula, contramarca e armazém.
2. **Lê todas as linhas da fatura.** Quando há declaração de exportação do país de expedição, cruza
   cada linha pela referência da peça e tira daí a origem.
3. **Agrupa as linhas em adições** por código TARIC e por origem.
4. **Procura cada código e origem na pauta guardada** (ver [secção 13](#13-onde-ficam-os-dados)).
5. **Confere os totais.** Na zona 2 vês as cinco etapas, com o estado de cada uma:

   | Etapa | Estado |
   |---|---|
   | Leitura | linhas e documentos |
   | Agregação | códigos e adições |
   | Pauta | consultas feitas |
   | Decisões | por decidir ou fechadas |
   | Verificação | tudo confirmado ou em aberto |

### 🧮 Cálculos

| Elemento | Como é calculado | Base legal |
|---|---|---|
| **Valor aduaneiro** | Total da fatura (mercadoria + frete), repartido pelas adições na proporção do valor | arts. 70.º e 71.º CAU |
| **Direitos ad valorem** | Taxa TPT da pauta × valor da adição | Pauta (TPT) |
| **Direitos específicos** | EUR por 100 kg × massa líquida da adição ÷ 100 | Pauta (TPT) |
| **Preferência 400** | Só nas adições com «união aduaneira» na pauta e com A.TR no processo. Direito 0 % e menção F16. | Decisão n.º 1/95 do Conselho de Associação CE-Turquia |
| **Preferência 100** | Processo sem A.TR, ou adições que a pauta guardada põe fora da união aduaneira (agrícolas, aço CECA). Com A.TR e sem registo na pauta, a adição fica com a 400 e um aviso para confirmar. | Decisão n.º 1/98; Acordo CECA–Turquia (1996) |
| **IVA** | Taxa da pauta guardada × (valor + optativas + direitos). Sem taxa na pauta, aplica 23 % e avisa. | arts. 17.º e 18.º CIVA; Listas I e II |
| **Optativas (terrestre)** | 6,89 EUR por 100 kg ou fração da massa bruta, repartidas pelas adições (código G1VDA) | OC 25092/2025 (regra do escritório) |

✏️ Na tabela das adições podes **mudar a preferência** de cada adição (auto, 100, 300, 400). A página
avisa que a escolha foi feita à mão, para confirmares a prova de origem.

### ❓ Dúvidas e observações (zona ?)

- **Decisões:** escolhas que mudam o resultado, como o código de uma linha duvidosa. Carregas na opção
  certa e a decisão fica gravada.
- **Observações a confirmar:** pontos que o operador tem de conferir. Carregas em **Confirmar** em cada um.
- Enquanto houver **decisões por fechar**, a verificação fica **bloqueada**.

### 📦 Saída (zona 3)

![Saída de uma DAIN: totais, botões de descarga, avisos e adições](img/dain-saida.png)

*Exemplo com dados fictícios: azeite da Turquia com direito específico, IVA a 6 % e preferência escolhida à mão.*

- **Totais:** adições, valor aduaneiro, direitos, IVA e optativas.
- **Botões:**
  - **Descarregar Excel + XML**;
  - **Só o Excel**;
  - **Só o XML**;
  - **Copiar XML**.

  📌 O XML vem dentro de um `.zip`, porque a plataforma não deixa descarregar `.xml` diretamente.
- **A conferir antes de usar:** lista de avisos. Exemplos:
  - adições sem pauta;
  - IVA diferente de 23 %;
  - direito específico;
  - preferência escolhida à mão;
  - formato da contramarca N337;
  - designações em língua estrangeira.
- **Ver as adições:** em cada adição vês o TARIC, a fonte (pauta ou «por confirmar»), a origem, a
  preferência, o código adicional nacional (Rxxx), as menções (ex.: Y069, 3Y17), as massas, o valor
  e o IVA.
  - Os campos de código adicional e de menções são editáveis.
  - Nas adições de aço, o botão de menções em falta junta a Y824 (Reg. 833/2014) e a Y137 (CBAM, isenção
    *de minimis*).

### 💾 Processos gravados

- Cada DAIN fica gravado com os dados, as linhas, as decisões e os campos.
- Na Entrada, a lista de processos permite **reabrir** um processo sem voltar a ler os documentos.
- O botão **«Voltar ao exemplo …»** reabre o processo de demonstração.

### 🏷️ Nome dos ficheiros

`<TIPO>_<CLIENTE>_<AAAAMMDD>_<ID>`

- O ID é a matrícula. Sem matrícula, é o número do processo.
- Nos trânsitos junta-se `_P<NRL>`.

---

## 7. DAEX, A.TR e certificado de origem

### 📤 DAEX (exportação)

- **Documentos:** faturas, packing list e CMR.
- **Saída:**
  - Excel e XML **PT515C**;
  - semáforo com o que impede (🔴), o que está por confirmar (🟡) e o que está confirmado (🟢).
- O XML sai verificado com o catálogo de erros e fica em **XML emitidos e correções**.

### 🇹🇷 A.TR

- **Documentos:** o DAE (ou a declaração de exportação) e a fatura para a Turquia.
- **Saída:**
  - **Word para imprimir no impresso oficial**, a 100 %, sobre o formulário;
  - **Rascunho PDF**, com a marca *DRAFT – FOR APPROVAL*, só para conferir.
- O Word e o PDF **não são emitidos** quando falta a designação completa, o MRN ou o número da fatura.
  A página diz o que falta: escreve-o nas notas e processa de novo.
- ⚖️ O A.TR prova a **livre prática** na união aduaneira, não a origem (Decisão n.º 1/2006 do Comité
  de Cooperação Aduaneira CE-Turquia).

### 🏛️ COO (certificado de origem não preferencial)

- Prepara as casas do modelo da Câmara de Comércio a partir do DAE e das faturas.
- Base legal: arts. 59.º a 61.º CAU (origem não preferencial).

---

## 8. Trânsito T1 e T2

### ✍️ Campos obrigatórios (na Entrada)

| Campo | Exemplo | Nota |
|---|---|---|
| Estância de partida | PT000284 | Onde a mercadoria está |
| Estância de destino | TR160400 | |
| NRL | 132 | Só o número sequencial. O NRL só se pede nos trânsitos. |
| Matrícula | 34ABC123 | É confrontada com o CMR, o DAE e a fatura |
| Nacionalidade | TR | Código ISO de 2 letras |

O Bojador **usa estes valores tal como os escreves** e nunca os deduz dos documentos.

### 📦 Saída

- XML **CC015C**, verificado com o catálogo de erros e guardado em **XML emitidos e correções**.
- **Semáforo** e lista **«A fazer»**.
- **✏️ Rever o XML:** escreve só o que muda (ex.: «massa líquida da adição 2 = 300,25») e carrega
  em **Reemitir o XML**. Sai o `_rev2`, `_rev3`…

📌 Regras automáticas do escritório:

- o N822 nunca entra no T1 ou no T2;
- nas adições 2 e seguintes, a massa bruta é 0 (inteiro).

⚖️ Base legal:

- trânsito externo (T1): art. 226.º CAU;
- trânsito interno (T2): art. 227.º CAU;
- com países terceiros: Convenção relativa a um regime de trânsito comum.

### 🔎 VALT1 (conferir um T1 ou T2 recebido)

- Confere o MRN (formato, país, tipo e dígito de controlo), as estâncias, a data-limite, as adições,
  as massas e os volumes contra a fatura, a packing list e o CMR.
- Diz como confirmar no *MRN Follow-up* da Comissão.

---

## 9. Análises e pareceres

Os serviços de análise (CLASS, MED, ORIG, VALOR, CONF, SEG, ESTUDO, FICHA, REEMB, REGIMES, AA, AP, NT,
SANIT, COO, VALT1) devolvem uma **resposta escrita** na zona 3. Todas seguem o mesmo padrão:

- 🎯 a **conclusão** primeiro, depois o fundamento;
- ⚖️ a **base legal** (artigo e regulamento);
- 🔗 as **fontes** consultadas, com a data, quando há pesquisa web;
- 🚦 o **semáforo** por tema:
  - 🟢 confirmado nos documentos;
  - 🟡 a confirmar;
  - 🔴 impede a declaração;
- 👉 os **próximos passos**.

> 🔒 **Regra:** o Bojador não inventa números, taxas, códigos, artigos, acórdãos, IPV, datas, nomes,
> NIF, EORI, MRN nem números de documento. O que falta aparece como **[a confirmar]**.

---

## 10. Os outros separadores

| Separador | Como usar | Notas |
|---|---|---|
| 🧭 **Classify** | Descreve o produto (função, material, máquina a que se destina) ou larga a ficha técnica, as fotos ou a fatura. Há três modos: **Rumo** (código rápido), **Sonda** (só as provas) e **Carta** (parecer completo). | Mostra o **atributo decisivo**. Recomenda pedir uma IPV quando há dúvida com impacto (art. 33.º CAU). |
| 🛡️ **Medidas TARIC** | Indica os códigos e a origem (ex.: 8536 50 19 00, origem CN) ou larga a fatura. | Blocos: direitos, preferência, anti-dumping, aço, contingentes, CBAM, restrições, IVA e IEC. Sem taxas de memória. |
| 🚫 **Sanções** | Indica a mercadoria, os países e os parceiros, ou larga os documentos. | ❗ Uma pesquisa web **não é um *screening* formal**. Os parceiros têm de ser pesquisados nas listas oficiais. |
| ✉️ **Comunicação** | Cola o email ou ofício e diz a quem se destina. | Diagnóstico, dados em falta e duas versões prontas a enviar. Nunca nomeia funcionários da AT. |
| 🪪 **Validar operador** | Escreve os NIF-IVA e EORI ou larga os documentos. | Consulta em direto. O resultado vale para a data e hora da consulta. Um NIF-IVA não prova o EORI, e vice-versa. |
| 📡 **Radar** | Não precisa de documentos. Podes indicar temas (ex.: aço, Turquia, CBAM). | EUR-Lex, Comissão, OMA, OMC e AT: o que muda e as ações a tomar. |

---

## 11. XML emitidos e correções

Cada XML emitido (DAIN, DAEX, T1, T2) fica guardado nesta zona, já verificado com o **catálogo de erros**.

### 🔧 Quando o portal rejeita um XML

1. Escolhe o XML na lista, ou **larga aqui o XML rejeitado**.
2. **Cola a mensagem de erro do portal.** Se a deixares vazia, o Bojador só verifica o XML com o catálogo.
3. Carrega em **«Corrigir e emitir o _rev»**.
4. Vês **o que mudou**. Depois descarregas ou copias o XML `_rev` seguinte, **sem voltar a meter documentos**.

### 🟡 Erro novo

- Se o erro não estiver no catálogo, o Bojador pede a correção ao modelo e assinala-a com 🟡
  (**conferir antes de submeter**).
- Carrega em **«Guardar esta correção como lição»** para o próximo XML já sair corrigido.

---

## 12. Auto-evolução: lições e regras

- **Lição:** uma correção tua a um resultado, escrita numa frase.
  - Exemplo: «neste cliente a estância de partida é sempre PT000284».
  - Fica guardada e **segue com os pedidos seguintes** do mesmo serviço.
- **Regra do escritório:** uma decisão firme, com base legal, guardada na pauta de regras.
  - Exemplos: «com A.TR, as linhas de origem China declaram-se com origem CN, preferência 400 e F16»;
    «optativas no transporte terrestre: 6,89 EUR por 100 kg».
- Quando há **3 ou mais lições** sobre o mesmo serviço, a página sugere passá-las a regra
  (skill *bojador-regras-decididas*, com a confirmação do despachante).
- ⚖️ Uma lição **nunca prevalece sobre a lei nem sobre a pauta em vigor**.

Para apagar uma lição: **Lições guardadas** → **Apagar**.

---

## 13. Onde ficam os dados

A página grava na sua própria base de dados, partilhada por todos os utilizadores do escritório.

| Coleção | O que guarda | Quem escreve |
|---|---|---|
| `pauta` | TARIC, restrições, direitos, IVA, menções e código adicional, por código NC (8 dígitos) e origem | O Claude, com a skill *taric-bojador*, depois de consultar a pauta da AT |
| `regras` | Regras do escritório, com a base legal | O despachante, com o Claude |
| `licoes` | Lições da auto-evolução e das correções de XML | A página |
| `processos` | Processos DAIN: dados, linhas, decisões e campos | A página |
| `triagem` | Cada triagem: proposta, serviço final, confiança, modo, motivo e quem decidiu | A página |
| `xmls` | Os XML emitidos e as revisões `_rev` | A página |

### 🛡️ A pauta guardada é a base dos cálculos

- Uma adição sem registo na pauta aparece como **«por confirmar»**: sem direitos calculados, IVA a 23 % e, se houver A.TR, preferência 400, sempre com aviso.
- Para preencher a pauta, pede ao Claude, por exemplo:

  > «/taric 8482 50 00, origem CN, grava na página do Bojador 3»

- Cada registo tem a **data da consulta**. Confirma o TARIC à **data de aceitação** da declaração.

### 🔒 Privacidade

- A base de dados tem dados de clientes. Partilha a página **só com quem trabalha nos processos**.
- O código da página tem a configuração do operador (garantia e código de acesso). **Não o publiques.**

---

## 14. Limitações da versão 3.0

| ❗ Limitação | O que fazer até à correção |
|---|---|
| 💱 Não converte moeda | Fatura noutra moeda: converte à taxa do art. 53.º CAU e do art. 146.º do Reg. de Execução (UE) 2015/2447 e confere o XML |
| 🛡️ Não calcula anti-dumping nem direitos compensatórios | Calcula à parte e acrescenta o código adicional TARIC e a linha de imposição no XML |
| 🏷️ O código adicional TARIC não vai para o XML | Acrescenta-o à mão |
| 🏢 A estância de importação está fixa em PT000830 | Confirma e corrige no XML de outras estâncias |
| 📊 O Excel não segue o modelo MOD-IMP-001 | Usa-o para conferir. Não o envies como modelo oficial |
| 👥 Qualquer utilizador pode validar a triagem | Combina no escritório que só o despachante valida |
| ⚙️ A configuração do operador está no código da página | Não partilhes o código da página |
| 🗂️ Os XML não vão para o Drive | Descarrega os que tens de arquivar |

---

## 15. Lista de verificação antes de submeter

- [ ] O **serviço** está certo (validado ou revisto na triagem).
- [ ] Todas as **adições** têm pauta («pauta», e não «por confirmar»).
- [ ] O **TARIC** está confirmado à data de aceitação.
- [ ] A **preferência** de cada adição corresponde à prova apresentada (A.TR, EUR.1, REX).
- [ ] O **IVA** de cada adição está certo (Listas I e II do CIVA).
- [ ] **Direitos específicos:** a massa líquida está certa.
- [ ] As **menções** e os **códigos adicionais** estão preenchidos (ex.: Y069, Y824, 3Y17, Rxxx).
- [ ] Não há **decisões por fechar** nem **observações** por confirmar.
- [ ] Os **totais** (valor, massas, volumes) batem com os documentos.
- [ ] A **moeda** é EUR, ou foi convertida.
- [ ] Os avisos de **«A conferir antes de usar»** estão todos tratados.

---

## 16. Resolução de problemas

| Mensagem | Causa | Solução |
|---|---|---|
| «Sem gravação nesta vista» | A página foi aberta fora da tua conta | Abre-a a partir da tua conta no Claude |
| «A leitura não está disponível nesta vista da página.» | O acesso ao modelo não está disponível | Abre a página no Claude, com sessão iniciada |
| «Permissão não concedida para ler os documentos.» | Recusaste o pedido de autorização | Volta a carregar e aceita o pedido |
| «Muitos pedidos seguidos: tenta daqui a um minuto.» | Limite de pedidos | Espera um minuto |
| «não encontrei linhas de fatura nos documentos» | Fatura ilegível ou em falta | Junta a fatura em PDF de melhor qualidade |
| «a resposta não veio no formato…» | Resposta incompleta do modelo | Carrega de novo em Processar |
| «… tem mais de 50 MB e foi ignorado.» | Ficheiro demasiado grande | Divide ou comprime o PDF |
| «Indica a estância de partida e a de destino.» (e semelhantes) | Faltam campos do trânsito | Preenche os 5 campos do trânsito |
| «a soma das linhas mais o frete … não bate com o total da fatura» | Linha em falta ou desconto | Confere a fatura linha a linha |
| «fatura em USD: este protótipo ainda não converte moeda» | Moeda estrangeira | Ver [secção 14](#14-limitações-da-versão-30) |
| O portal rejeitou o XML | Erro de estrutura | [Secção 11](#11-xml-emitidos-e-correções): cola o erro e emite o `_rev` |

Para interromper uma leitura longa, carrega em **Parar**. Nada é alterado.

---

## 17. Glossário

| Termo | Significado |
|---|---|
| **A.TR** | Certificado de circulação que prova a livre prática na união aduaneira UE-Turquia |
| **CAU** | Código Aduaneiro da União, Reg. (UE) n.º 952/2013 |
| **CC015C** | Mensagem XML da declaração de trânsito (NCTS) |
| **CC415A** | Mensagem XML da declaração de importação (DAIN) |
| **CBAM** | Mecanismo de Ajustamento Carbónico Fronteiriço, Reg. (UE) 2023/956 |
| **DAE / DAEX** | Documento administrativo de exportação / declaração de exportação |
| **DAIN** | Declaração aduaneira de importação |
| **EORI** | Número de registo e identificação dos operadores económicos (art. 9.º CAU) |
| **F16** | Código de procedimento adicional usado com a preferência 400 (A.TR) |
| **GRN** | Número de referência da garantia |
| **IPV** | Informação pautal vinculativa (art. 33.º CAU) |
| **LRN / NRL** | Número de referência local da declaração |
| **MRN** | Número de referência do movimento |
| **N337** | Documento precedente: título de depósito temporário (contramarca) |
| **Preferência 100 / 300 / 400** | 100: direito de país terceiro; 300: preferência pautal; 400: união aduaneira (Turquia) |
| **PT515C** | Mensagem XML da declaração de exportação |
| **RGI** | Regras Gerais Interpretativas da Nomenclatura Combinada |
| **STADA** | Sistema de tratamento automático das declarações aduaneiras da AT |
| **TPT** | Taxa da pauta (direito de país terceiro) |
| **Triagem** | Escolha automática do serviço a partir dos documentos |
| **VIES** | Sistema de intercâmbio de informações sobre o IVA |

---

## 18. Bases legais

| Tema | Base legal |
|---|---|
| Responsabilidade do declarante | art. 15.º, n.º 2, CAU |
| Representação aduaneira | art. 18.º CAU |
| EORI | art. 9.º CAU |
| IPV | art. 33.º CAU |
| Conversão cambial | art. 53.º CAU; art. 146.º do Reg. de Execução (UE) 2015/2447 |
| Origem não preferencial | arts. 59.º a 61.º CAU |
| Origem preferencial | art. 64.º CAU |
| Valor aduaneiro | arts. 69.º a 76.º CAU |
| Reembolso e dispensa | arts. 116.º a 123.º CAU |
| Depósito temporário (90 dias) | arts. 147.º a 152.º CAU; art. 149.º CAU |
| Retificação e anulação | arts. 173.º e 174.º CAU |
| Regimes especiais | arts. 210.º a 262.º CAU |
| Trânsito externo e interno | arts. 226.º e 227.º CAU |
| União aduaneira UE-Turquia | Decisão n.º 1/95 do Conselho de Associação CE-Turquia |
| Produtos agrícolas UE-Turquia | Decisão n.º 1/98 do Conselho de Associação CE-Turquia |
| A.TR | Decisão n.º 1/2006 do Comité de Cooperação Aduaneira CE-Turquia |
| IVA na importação | arts. 17.º e 18.º CIVA; Listas I e II |
| VIES | Reg. (UE) n.º 904/2010 |
| CBAM | Reg. (UE) 2023/956 |

---

## 19. Histórico de versões

| Versão | Data | Alterações |
|---|---|---|
| 3.0 | 2026-12-02 | Triagem automática com validação nos primeiros 100 processos; IVA e preferência por adição; direitos específicos; todos os DAIN gravados e reabríveis; dados do Bojador 2 migrados (pauta, regras, lições e processo de exemplo) |

---

*Ferramentas de construção e testes: [`bojador-3/ferramentas/`](../ferramentas/README.md).*
