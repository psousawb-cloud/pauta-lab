# Página Bojador 2: coleção `pauta`

Estudo da página na versão 1796030601-9826, feito em 2026-12-01. Se a página mudar, confirmar com `read_artifact` antes de mudar o formato.

## Onde fica
- **Artefacto:** "Bojador 2", slug `3713df00-9a82-483b-aaaf-f32922e96422`.
- **Ferramentas:** `db_get`, `db_list`, `db_write` do servidor claude-artifacts.
- **Leitura em direto:** a página lê `pauta` (e também `regras`, `licoes`, `processos`, `xmls`) com `onSnapshot`. Um `db_write` aparece logo na página.
- **Escrita:** a página nunca escreve em `pauta` nem em `regras`. Tudo o que lá está foi gravado por fora.

## Chave
`pauta/<NC8>_<ISO2>`, por exemplo `pauta/84825000_CN`.
- **NC8:** os 8 primeiros dígitos do código da linha do processo, ou seja, do GTIP da fatura ou da decisão do operador.
- **ISO2:** a origem da linha.
- **Chave não corresponde:** se o NC8 correto for outro, a página só liga o registo quando a linha do processo for corrigida.

## Campos que a página lê (todos string)
| Campo | Formato | O que a página faz com ele |
|---|---|---|
| `taric` | `^\d{10}$` | Usa-o e marca a adição "TARIC confirmado". Sem ele, usa `NC8+"00"` e conta-a como "falta consultar a pauta". No XML, `taricCode = taric.slice(8,10)`. |
| `restricoes` | Siglas separadas por vírgulas, ex.: `IMPCTRL, ICI 017, ICI 077, UNSUP` | Texto livre, mostrado no Excel (coluna Restrições, folha Pauta) e enviado aos prompts. `/UNSUP/` liga a unidade suplementar, que fica igual à quantidade da fatura. `/ICI\s*(077\|078\|107)/` sem `codAd` gera um aviso. |
| `direitos` | ex.: `TPT 8 %; IVA 23%` ou `TPT 6,5 %; união aduaneira TR 0 %; IVA 23%` | A taxa vem de `/TPT\s*([\d,]+)\s*%/` (vírgula decimal), e só se usa sem A.TR. Sem "TPT x %", a adição fica "sem taxa". |
| `mencoes` | Códigos de 4 caracteres separados por vírgulas, ex.: `Y069, 3Y17` | Cada `^[0-9A-Z]{4}$` vira `AdditionalReference{referenceNumber:"DEC", type}` no XML. O que não tiver 4 caracteres é descartado sem aviso. |
| `codAd` | Códigos de 4 caracteres, ex.: `R216` | Cada um vira `NationalAdditionalCode` no XML. |
| `data` | `AAAA-MM-DD` | Data da consulta, mostrada e enviada aos prompts. |

O que o operador escreve na página nos campos "Cód. adicional" e "Menções" de cada adição **substitui** `codAd` e `mencoes` do registo. O registo é a proposta e o operador tem a última palavra.

### Ferro e aço (NC8 começado por 72 ou 73)
A página avisa (`faltaAco`) se `mencoes` não tiver:
- uma do Reg. (UE) 833/2014: `Y824, L139, L143, Y878, Y859`;
- uma da CBAM: `Y137, Y128, Y238, Y134, Y135, Y424, Y237`.

## Campos extra (a página ainda não os mostra, mas não os rejeita)
| Campo | Para quê |
|---|---|
| `designacao` | Descrição da subdivisão na pauta |
| `unidadeSupl` | Unidade suplementar (`p/st`, `l`, `m²`…), vazio se não houver |
| `condicoes` | Uma frase por medida: sigla → área → documentos aceites → menção escolhida e porquê |
| `codAdTaric` | Código adicional TARIC (anti-dumping por fabricante). A página ainda não o leva ao XML: avisar |
| `fontes` | URLs consultados |
| `estado` | `confirmado` ou `a confirmar` |
| `nc8Fatura` | NC8 da fatura, quando for diferente do NC8 correto |
| `gravadoPor` | `taric-bojador` |

## Limitações atuais da página (para dizer ao Paulo quando importarem)
- `pautaTxt()` envia aos prompts só `taric · restricoes · direitos · data`. As menções, os códigos adicionais e as condições não chegam aos separadores Classify e Medidas.
- A tabela da pauta em `renderProc` (com a ligação "Abrir" para a AT) é construída mas nunca é mostrada.
- Os campos extra (`condicoes`, `unidadeSupl`, `codAdTaric`, `estado`) ainda não aparecem no ecrã. Por isso um valor "a confirmar" em `codAd` ou `mencoes` chega ao XML como se estivesse confirmado.
- **IVA fixo a 23 %:** o cálculo da DAIN faz `a.iva = r2(a.baseIva * 0.23)` e o XML declara B00 a 0,23 para todas as adições. Uma taxa de 6 %, 13 % ou das regiões autónomas tem de ser corrigida à mão. Visto na versão estudada a 2026-12-02.
- **A.TR por processo:** com `P.atr` marcado, todas as adições levam preferência 400 e taxa 0, mesmo as que não têm direito à união aduaneira (agrícolas, CECA, regime 3151).
- **Direitos só em percentagem:** a taxa vem de `TPT x %`. Um direito específico (EUR/100 kg) deixa a adição "sem taxa", com direitos 0. Anti-dumping e outros direitos adicionais também não são calculados.

## Exemplos reais (gravados antes desta skill)
```json
{"pauta/39269097_TR": {"taric":"3926909790","restricoes":"VETCTR, TRIMP, FGGIMP, ICI 017, ICI 085, ICI 107","direitos":"TPT 6,5 %; união aduaneira TR 0 %; IVA 23%","mencoes":"Y930, Y904, Y160, 3Y17, 3Y85","codAd":"R216","data":"2026-11-25"}}
{"pauta/40092200_TR": {"taric":"4009220090","restricoes":"IMPCTRL, ICI 017, ICI 077","mencoes":"Y069, 3Y17","codAd":"R162"}}
{"pauta/73181595_TR": {"taric":"7318159589","restricoes":"CBAM","direitos":"TPT 3,7 %; …; STDUM, CTDUM (a rever); IVA 23%"}}
```
Servem de precedente para manter a coerência, por exemplo IMPCTRL → Y069. Não servem de fonte: confirmar sempre na pauta à data.
