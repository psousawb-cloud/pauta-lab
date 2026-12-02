# Bojador 3: como reconstruir e testar a página

A página do Bojador 3 (`bojador-3/index.html`) **não está no git**. Tem os dados do
processo de exemplo de um cliente e a configuração do operador (garantia, código de acesso),
e este repositório é público. A cópia completa está no Google Drive, na pasta
«APP — repositório principal» (subpastas «01 · Bojador 3» e «00 · pauta-lab — cópia de segurança»),
e a versão em uso é a página publicada no Claude.

Esta pasta guarda o que é preciso para refazer a página a partir do Bojador 2.

| Ficheiro | Para que serve |
|---|---|
| `triagem_b3.js` | Código da triagem automática: escolhe o serviço a partir dos documentos e pede a validação do despachante nos primeiros 100 processos |
| `patch_b3.py` | Transforma o código do Bojador 2 no Bojador 3. Cada substituição confirma que encontra o texto as vezes esperadas e pára se não encontrar |
| `teste_b3.js` | 39 verificações em 6 cenários, com a IA e a base de dados simuladas (não grava em nenhuma página) |

## Reconstruir

1. Copiar o código da página do Bojador 2 para `bojador-3/index.html`.
2. Aplicar a transformação:

   ```bash
   python3 bojador-3/ferramentas/patch_b3.py bojador-3/index.html bojador-3/ferramentas/triagem_b3.js
   ```

## Testar

```bash
cd bojador-3/ferramentas && node teste_b3.js
```

Os testes precisam do Playwright com o Chromium. As capturas de ecrã ficam em `saida/`,
que não entra no git (mostram dados do exemplo). Para as gravar noutra pasta,
definir `B3_SAIDA`.

## Regras da triagem

- Processos 1 a 100: o despachante valida sempre a escolha do serviço.
- Depois dos 100: o Bojador escolhe sozinho, mas volta a pedir a validação quando a confiança
  fica abaixo de 75 %, quando há um alerta 🔴, quando não há proposta ou quando o utilizador
  ligou «pedir sempre a validação».
- As correções do despachante (as últimas 30) seguem com o pedido seguinte, para o Bojador aprender.
