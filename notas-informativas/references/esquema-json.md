# 🧩 Formato do `boletim.json`

Um ficheiro por boletim (ou nota avulsa). É a fonte do PDF e dos emails e fica no Drive como memória para o seguimento da semana seguinte.

Datas sempre em ISO (`AAAA-MM-DD`); o script mostra-as como `DD-MM-AAAA`. Texto em PT-PT, sem emojis.

```json
{
  "modo": "semanal",                      // "semanal" ou "avulsa"
  "letra": "A",                           // só na avulsa (A, B… na mesma semana); opcional
  "data": "2026-12-04",                   // data de emissão; dá a semana ISO (S49) e o n.º NI-2026-S49
  "periodo": ["2026-11-27", "2026-12-04"],// só no semanal: início e fim do período coberto
  "titulo": "Boletim Aduaneiro e Regulamentar UE",   // opcional (este é o valor por defeito)
  "em_resumo": ["…"],                     // opcional; sem ele, o script usa o «em_resumo» de cada notícia

  "noticias": [{
    "id": "ppwr-mandatario",              // curto, único; usado na distribuição e no calendário
    "tema": "Embalagens",                 // palavra do mapa de temas
    "titulo": "…",
    "fase": "acordo_provisorio",          // código de references/ciclo-legislativo.md
    "data_fase": "2026-12-01",            // data do comunicado que fixa a fase
    "procedimento": "2025/0395(COD)",     // opcional
    "em_resumo": "…",                     // 1–2 frases
    "o_que_muda": ["…"],
    "quem": ["…"],
    "nao_afetados": ["…"],                // opcional: quem fica de fora, quando evita confusões
    "desde_quando": ["Hoje: …", "Próximo passo: …"],
    "o_que_fazer": ["…"],
    "base_legal": ["Reg. (UE) 2025/40 (PPWR), art. 45.º, n.º 3"],
    "fontes": [{"titulo": "Conselho da UE, comunicado", "url": "https://…", "data": "2026-12-01"}],
    "nc": ["todos os produtos embalados"] // indicativo, para a segmentação; opcional
  }],

  "seguimento": [{"titulo": "…", "texto": "…", "fase": "adotado", "url": "https://…"}],   // opcional
  "em_observacao": ["…"],                                                                   // opcional
  "calendario": [{"data": "2026-12-31", "evento": "…", "noticia": "ppwr-mandatario"}],      // opcional

  "distribuicao": [{
    "cliente": "ALFA FOODS",              // nome curto, como na ficha e na pasta do Drive
    "email": "compras@alfa.pt",           // vazio → não se cria rascunho
    "contacto": "Ana Silva",              // opcional
    "saudacao": "Cara Dra. Ana Silva",    // opcional; por defeito «Caro Cliente»
    "intro": "…",                         // 1–2 frases sobre os produtos e fluxos deste cliente
    "noticias": [{"id": "ppwr-mandatario", "nivel": "direto", "motivo": "…"}]   // nivel: "direto" ou "possivel"
  }],

  "remetente": {"nome": "Paulo J. Sousa", "funcao": "Despachante Oficial n.º 714",
                "empresa": "Barsan Global Logistics Portugal", "email": "", "telefone": ""}
}
```

(Os comentários `//` são só explicação: o ficheiro real é JSON simples, sem comentários.)

## Regras que o `validar` confere
- ❌ Campos obrigatórios de cada notícia; fase fora da lista; nenhuma fonte oficial (domínios `europa.eu`, `consilium.europa.eu`, `europarl.europa.eu`, `eur-lex.europa.eu`, `portaldasfinancas.gov.pt`, `wcoomd.org`); `id` repetido; distribuição com notícia inexistente ou cliente sem notícias.
- ⚠️ Palavras de lei já aplicável («em vigor», «já se aplica», «foi aprovado»…) numa fase anterior à adoção; «(a confirmar)» por rever; emojis; email em falta ou repetido entre clientes; fonte secundária.
