# ⚖️ Em que fase está? Ciclo legislativo da UE para notas a clientes

O código da coluna **Fase** é o que vai no campo `fase` do JSON. O script põe a etiqueta com a cor certa.

## 1. 🏛️ Quem é quem (não confundir)
- **Conselho da UE** (ministros dos Estados-Membros; presidência rotativa) = colegislador, com o Parlamento. É este que publica os comunicados de «Council of the EU».
- **Conselho Europeu** (chefes de Estado e de Governo; presidente António Costa em 2026) = orientações políticas; **não legisla**.
- **Conselho da Europa** = organização fora da UE (direitos humanos). Nada a ver com o boletim.
- **Coreper** = embaixadores dos Estados-Membros; confirma acordos e mandatos, mas a adoção formal é do Conselho.

Se o pedido disser «aprovado no Conselho Europeu» e a fonte for um comunicado do Conselho da UE, corrigir na conversa, com delicadeza.

## 2. 🔁 Processo legislativo ordinário (COD): regulamentos e diretivas com o PE

| Fase (código) | Etiqueta no boletim | Palavras típicas no comunicado (EN) | O que significa para o cliente | Cor |
|---|---|---|---|---|
| `proposta` | Proposta | *Commission proposes*, *proposal* | Ainda não muda nada. É o ponto de partida; o texto vai mudar. | cinzento |
| `posicao` | Em negociação | *Council agrees negotiating mandate / position / general approach*; *MEPs adopt position*, *committee vote*, *ready for negotiations* | Ainda não muda nada. Mostra para onde vai o texto. | cinzento |
| `acordo_provisorio` | Acordo provisório | *provisional (political) agreement*, *strike a deal*, *reach a deal*, *trilogue* | Texto quase final, mas **ainda não é lei**: a regra atual mantém-se até à publicação e à data de aplicação. | âmbar |
| `acordo_confirmado` | Acordo confirmado | *Coreper / member states' representatives endorse(d)*, *committee endorsed the deal* | Igual: ainda falta a adoção formal pelo PE e pelo Conselho. | âmbar |
| `aprovado_pe` | Aprovado pelo PE | *Parliament gave its final green light*, *MEPs endorsed the agreement* (plenário) | Falta a adoção pelo Conselho e a publicação. | âmbar |
| `adotado` | Adotado | *Council adopts*, *final green light*, *formally adopted* (depois do PE) | **É lei**; falta a publicação no JO. Ver a data de aplicação. | azul |
| `publicado` | Publicado no JO | *published in the Official Journal*, *enters into force on* | Ver a data de aplicação e preparar. | azul |
| `em_aplicacao` | Já se aplica | *applies from* (data já passada), *immediate effect*, *with effect from today* | **Já se aplica: agir.** | vermelho |
| `orientacao` | Orientação | *guidelines*, *Q&A*, *FAQ*, *recommendation*, *notice* | Não é lei nova: explica como aplicar. | cinzento |

🔎 **Duas datas diferentes:** «entrada em vigor» (o ato passa a existir) ≠ «data de aplicação» (as obrigações começam). Ex.: o PPWR, Reg. (UE) 2025/40, entrou em vigor a 11-02-2025 e aplica-se desde 12-08-2026, com obrigações escalonadas até 2030 e depois.

## 3. ⚡ Atos só do Conselho (sem codecisão)
- **Sanções** (PESC, regulamento do Conselho): *Council adopts* + publicação no JO no mesmo dia ou no seguinte → normalmente `em_aplicacao` de imediato. Ler as derrogações e os períodos de transição (*wind-down*).
- **Suspensões e contingentes pautais autónomos** (regulamentos do Conselho, normalmente para 1 de janeiro e 1 de julho): `adotado` até à publicação; depois `publicado` com a data de aplicação.
- **Renovações** (ex.: prorrogar um regime de sanções): só entra no boletim se mudar listas, produtos ou derrogações.

## 4. 🤝 Acordos comerciais
| Passo | Fase | Para o cliente |
|---|---|---|
| Conclusão das negociações / rubrica | `posicao` | Ainda nada |
| Decisão do Conselho de assinatura · assinatura | `posicao` | Ainda nada; preparar provas de origem |
| Consentimento do PE | `aprovado_pe` | Falta a decisão de celebração |
| Decisão do Conselho de celebração / aplicação provisória | `adotado` | A data de início vem num aviso no JO |
| Início da aplicação (aviso no JO) | `em_aplicacao` | Preferências pautais disponíveis com a prova de origem certa (ver `origem-preferencial`) |

## 5. 🛠️ Atos da Comissão (delegados e de execução)
Ex.: direitos anti-dumping, regulamentos de classificação, alterações à NC, atos de execução do CBAM e do PPWR. Não vêm nos comunicados do Conselho nem do PE: só entram no boletim se o Paulo os pedir ou se aparecerem ligados a uma notícia da semana. Fase: `proposta` (projeto em consulta) → `publicado` → `em_aplicacao`.

## 6. 🚫 Palavras a evitar antes da adoção formal
Em `proposta`, `posicao`, `acordo_provisorio`, `acordo_confirmado` e `aprovado_pe`, **não escrever**: «foi aprovado/aprovada» (salvo «aprovou a sua posição»), «já está em vigor», «entrou em vigor», «já se aplica», «é obrigatório a partir de» sem «quando for publicado». O script `boletim.py validar` avisa quando as encontra; rever cada aviso (uma frase como «ainda não está em vigor» está certa).
