# Como ler a Pauta da AT e o TARIC

## Pauta da AT (Importação > Direitos e Outras Medidas)
- **URL:** `https://aduaneiro.portaldasfinancas.gov.pt/pauta/pf/medidas/consulta/importacao?separador=2&cod=<10 dígitos>&pais=<ISO2>&data=AAAA-MM-DD`
- **Parâmetros:**
  - `pais` filtra as linhas pela origem. O menu pode continuar a dizer "Escolher".
  - `separador` 0, 1 ou 2 abre Restrições, Direitos ou IVA. Pelo `web_fetch`, a resposta traz as três tabelas seja qual for o separador.
- **Confirmar o código consultado:** o sinal fiável é a linha `Código Pautal <10 dígitos>` seguida das tabelas de medidas. Esse código tem de ser o pedido. Se a resposta trouxer só a árvore da nomenclatura, o código não é declarável: ver as subdivisões listadas e escolher (§3 da skill).
- ⚠️ **Aviso falso:** o bloco "Aviso: Em contexto de Importação, este código é apenas agregador…" aparece no **fim de todas as respostas**, mesmo com código declarável (visto em 4016 93 00 90 e 6109 10 00 90). É uma janela escondida da página. Ignorá-lo.
- **Fonte oficial desde 2026-12-01:** o conector Parallel Search lê esta página (testado em 8482 50 00 90/CN e 6109 10 00 90/CN). O WebFetch normal recebe `robots_disallowed`, mas o Paulo decidiu usar o Parallel, uma consulta por par pedida pelo operador.

### Colunas
| Coluna | Significado |
|---|---|
| Medida | Sigla da medida (ver abaixo) |
| Área Geográfica | Vazio = todas as origens. `excl: IR` = todas exceto o Irão. Código de país = só essa origem |
| Adicional | Código adicional da linha (ex.: Rxxx nacional, ou código de IVA 1186) |
| Taxa | Só em Direitos |
| Condições | `+` = há condições, cujos documentos estão no TARIC (§ TARIC). `p/st`, `l`… na linha UNSUP = a unidade suplementar |
| Notas | Notas de rodapé, ex.: (CD 989) (DU 006) (EU 003) (TM 510) |
| Base Legal | `R 2261/98`, `D 142/96`… R = Regulamento, D = Decisão |

### Siglas vistas na pauta (o que se sabe; o resto confirmar na fonte)
| Sigla | Leitura |
|---|---|
| TPT | Direito aplicável a países terceiros (erga omnes). A taxa e a base mudam de código para código (visto 12 %, R 1734/96, em 6109 10 00 90): ler sempre na linha |
| UAD | União aduaneira UE-Turquia (D 142/96). 0 % só com A.TR ou prova de livre prática |
| PREF | Preferência por acordo. Só com prova de origem preferencial |
| SUSSH, AIRWO | Linhas a 0 % com condições (+). Não substituem a TPT sem a condição cumprida e documentada |
| UNSUP | Unidade suplementar (R 2658/87). A unidade aparece em Condições |
| IMPCTRL | Controlo à importação. Visto com `excl: IR`, R 267/12 (Irão), e com área UA, R 692/14 e R 2022/263 |
| Import control | Escrito assim, por extenso, na coluna Medida. Visto no cap. 73 (7318 15 82 90/CN): R 833/14, todas as origens exceto RU, nota CD 864, aço do anexo XVII. Documentos Y824, L139, L143, Y878, Y859. **Não é o IMPCTRL do Irão**: copiar "Import control" tal como está |
| LPQ, LPR | Restrições da Coreia do Norte (KP), R 2015/936 e R 2017/1836. Só se a origem for KP |
| CBAM | Mecanismo de ajustamento carbónico fronteiriço (Reg. (UE) 2023/956) |
| ICI xxx | Linha nacional. O código adicional (Rxxx) escolhe-se pelas `regras` da página |
| VETCTR, TRIMP, FGGIMP, MERIM, STDUM, CTDUM | Vistas em registos anteriores. Ler a descrição e a base legal na própria linha, sem interpretar de memória |
| LVC | E-commerce, venda à distância de bens importados (R 2026/382), 3 EUR |
| Union handling fee | Taxa de manuseamento da União (R 2026/2108), 2 EUR, para remessas de baixo valor |

### Tabela do IVA
- **Exemplo visto:** Continente N 23 % · R 6 % (adicional 1186) · Açores N 16 % / R 4 % · Madeira N 22 % / R 4 %. Há ainda adicionais sem taxa (1931, 1960, 1961).
- **Taxa a usar:** a taxa N, salvo prova da verba de taxa reduzida. Nesse caso, o adicional vai para `codAd`.

### Armadilhas da página
- **Subdivisão por arrasto:** o código terminado em 00 que não é declarável abre sozinho a primeira subdivisão. Caso visto: 8482 50 00 00 abriu 8482 50 00 20 em vez de 90.
- **Separador Restrições vazio:** pode não aparecer quando não há restrições para a origem. Também pode trazer só uma linha genérica (ex.: UNSUP). Reportar o que a página mostrou, linha a linha.
- **Uniões aduaneiras, e-commerce e taxa de manuseamento:** ficam abaixo da TPT. Ler a resposta até ao fim.

## TARIC da UE (documentos das condições)
- **URL:** `https://ec.europa.eu/taxation_customs/dds2/taric/measures.jsp?Lang=en&SimDate=AAAAMMDD&Area=<ISO2>&Taric=<10 dígitos>&LangDescr=en&ExpandAll=true`
- **Porquê usar:** `ExpandAll=true` mostra as condições de cada medida, com os códigos de documento e a sua descrição. Exemplo visto, controlo à importação (R 267/12, todas exceto IR):
  - Y949 "Goods other than those described in the footnotes linked to the measure";
  - C067 "Import authorisation for restricted goods and technologies";
  - Y069 "Goods not consigned from Iran".
- **Se não abrir** (em 2026-12-01 e 02 deu sempre `connect_error` ou página vazia pelo Parallel): não insistir. Uma tentativa, depois:
  - `https://www.tariffnumber.com/<ano>/<NC8>`: lista, por medida, os documentos ("Documents: Y949, C067, Y069") e as notas. Não diz como as condições se ligam. ⚠️ secundária.
  - `https://celna24.pl/en/customs-tariff/<10 dígitos>`: útil para ver as subdivisões TARIC. ⚠️ secundária.
  - Descrições dos códigos de documento: `web_search` com o código (ex.: "Y824 TARIC certificate"). Páginas oficiais da Comissão ou de alfândegas nacionais (Zoll, Revenue, SPF Finances) valem mais que blogues.
- **Códigos CBAM confirmados nas fontes oficiais:**
  - Y128: conta CBAM do declarante autorizado.
  - Y238: pedido de autorização pendente.
  - Y137: de minimis, até 50 t líquidas/ano por importador.
  - Y134, Y135, Y136: isenções.
  - Y237: mercadoria de origem UE.
