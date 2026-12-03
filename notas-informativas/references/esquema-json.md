# 🧩 Formato do `boletim.json`

Um ficheiro por boletim (ou nota avulsa). Dá o PDF de uma página e o email, e fica guardado como memória para o seguimento da semana seguinte.

Datas em ISO (`AAAA-MM-DD`); o script mostra-as como `DD-MM-AAAA`. Texto em PT-PT, sem emojis. Os comentários `//` abaixo são só explicação: o ficheiro real é JSON simples.

```json
{
  "modo": "semanal",                        // "semanal" ou "avulsa"
  "letra": "A",                             // só na avulsa (A, B… na mesma semana); opcional
  "data": "2026-12-04",                     // data de emissão → semana ISO (S49) e n.º NI-2026-S49
  "periodo": ["2026-11-27", "2026-12-04"],  // só no semanal
  "intro": "…",                             // opcional: uma frase antes do quadro

  "noticias": [{
    "id": "cbam-jusante",                   // curto e único
    "tema": "CBAM",                         // uma ou duas palavras
    "titulo": "CBAM alargado a 417 produtos de aço e alumínio",       // ~90 car.
    "o_que_e": "Conselho e Parlamento acordaram incluir no CBAM produtos transformados com muito aço ou alumínio e as vendas à distância.",  // ~220 car.
    "fase": "acordo_provisorio",            // código de references/ciclo-legislativo.md
    "data_fase": "2026-12-01",
    "quando": "Ainda não. Produtos novos a partir de 01-01-2028",      // ~70 car.
    "o_que_fazer": "Nada por agora. Identificar compras de produtos de aço ou alumínio transformados.",  // ~140 car.
    "fonte": {"titulo": "Conselho da UE", "url": "https://www.consilium.europa.eu/pt/press/press-releases/…", "data": "2026-12-01"},
    "apoio": [                              // não sai no PDF nem no email: para o Paulo responder a perguntas
      "Procedimento 2025/0419(COD); Reg. (UE) 2023/956",
      "Vendas à distância: certificados CBAM a partir de 01-07-2028, qualquer que seja o valor; responde o vendedor"
    ]
  }],

  "remetente": {                            // opcional: rodapé do PDF (o email leva a assinatura do Outlook)
    "departamento": "Departamento Aduaneiro",
    "empresa": "Barsan Global Logistics Portugal",
    "email": "", "telefone": ""
  }
}
```

## Regras que o `validar` confere
- ❌ Campos obrigatórios (`id`, `tema`, `titulo`, `o_que_e`, `fase`, `quando`, `o_que_fazer`, `fonte.url`); fase fora da lista; fonte não oficial (domínios `europa.eu`, `portaldasfinancas.gov.pt`, `wcoomd.org`); `id` repetido; mais de 6 notícias.
- ⚠️ Texto acima dos limites (cortar antes de gerar o PDF); palavras de lei já aplicável («em vigor», «já se aplica», «foi aprovado»…) numa fase anterior à adoção; «a confirmar» em texto que vai para o cliente; emojis.
- O `pdf` recusa um resultado com mais de uma página.
