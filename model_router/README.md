# model-router

Exemplos em Python de como **controlar o custo de chamadas a LLMs**: roteamento
entre provedores (OpenAI, Anthropic e Google GenAI), medição de tokens e de
custo, orçamento de tokens, cache de respostas e cache de prompt.

O repositório tem cinco projetos independentes em [src/](src/):

| Projeto | O que mostra | Tipo |
| --- | --- | --- |
| [model_router](#model_router--roteamento-entre-provedores) | Escolhe um nível de modelo (barato ou premium) e tenta os provedores até uma resposta passar no controle de qualidade | Scripts |
| [llm_costs](#llm_costs--chatbot-com-medidor-de-custo) | Chatbot de suporte com interface web que mostra tokens e custo de cada resposta | Servidor web |
| [token_budget](#token_budget--orçamento-de-tokens) | Corte do histórico do chat e saída estruturada para gastar menos tokens | Scripts |
| [response_caching](#response_caching--cache-de-respostas) | Cache da aplicação que evita repetir chamadas para o mesmo prompt | Scripts |
| [optimize_caching](#optimize_caching--cache-de-prompt) | Cache de prompt do provedor, implícito e explícito, e quanto ele economiza. Inclui uma cópia do chatbot do llm_costs como ponto de partida para otimizar o cache | Scripts e servidor web |

## Configuração

Você precisa de Python 3.12.6 ou mais novo e do [uv](https://docs.astral.sh/uv/).

1. Instale as dependências:

   ```bash
   cd model_router
   uv sync
   ```

2. Crie um arquivo `.env` na pasta `model_router` com as chaves de API:

   ```
   OPENAI_API_KEY=sk-...
   ANTHROPIC_API_KEY=sk-ant-...
   GEMINI_API_KEY=...
   ```

   Só o projeto `model_router` usa Anthropic e Google. Todos os outros usam
   apenas `OPENAI_API_KEY`. O cliente do Google também aceita
   `GOOGLE_API_KEY`.

   O `.env` está no `.gitignore`. Nunca faça commit dele.

### Carregar o `.env`

O `uv run` **não** carrega o `.env` sozinho. Sem a chave, você recebe
`openai.OpenAIError: Missing credentials`. Escolha uma destas formas:

- Passe o arquivo em cada comando:

  ```bash
  uv run --env-file .env python -m model_router.main
  ```

- Defina `UV_ENV_FILE` uma vez na sessão do terminal. Assim o `--env-file`
  fica implícito em todo `uv run`:

  ```bash
  export UV_ENV_FILE=.env
  uv run python -m model_router.main
  ```

- Use o [direnv](https://direnv.net/). O [.envrc](.envrc) já carrega o `.env`
  e define `UV_ENV_FILE`. Rode `direnv allow` uma vez.

O `.vscode/settings.json` define `python.terminal.useEnvFile`, mas isso só vale
para o terminal integrado do VS Code, não para outros terminais como o Warp.

Os comandos abaixo supõem que o `.env` já está carregado por uma dessas formas.

### Regra geral para rodar

Rode tudo **a partir da pasta `model_router`** e chame os módulos com `-m`:

```bash
uv run python -m <projeto>.<modulo>
```

Rodar o arquivo direto, por exemplo `python src/llm_costs/server.py`, falha nos
projetos que importam módulos do próprio pacote. A exceção são os arquivos com
hífen no nome, que o `-m` não aceita. Esses são chamados pelo caminho (veja
[token_budget](#token_budget--orçamento-de-tokens)).

## model_router — roteamento entre provedores

![Roteamento por qualidade: retorna a primeira resposta aceitável do nível escolhido](img/quality-aware-routing.png)

O roteador escolhe um nível de capacidade (barato ou premium) para cada prompt.
Depois chama os provedores daquele nível, um de cada vez, e retorna a primeira
resposta que passa no controle de qualidade da aplicação. Cada chamada informa
os tokens usados e o custo em dólares.

### Como rodar

| Comando | O que mostra |
| --- | --- |
| `uv run python -m model_router.main` | Um prompt enviado ao modelo barato de cada provedor, com tokens e custo |
| `uv run python -m model_router.completion_gate` | O controle de qualidade aplicado a duas respostas prontas (sem chamar API) |
| `uv run python -m model_router.llm_completion_router` | O roteamento por qualidade nas requisições de exemplo |
| `uv run python -m model_router.resilient` | O mesmo roteamento, mas resistindo a erros de API dos provedores |

O `model_router.main` precisa das três chaves. Os roteadores só chamam um
provedor quando o anterior falha, então talvez nem todas as chaves sejam
usadas.

### Código

Todos os módulos estão em [src/model_router/](src/model_router/).

**[providers.py](src/model_router/providers.py)** é a camada comum, usada por
todos os outros módulos.

- `Completion`: dataclass que padroniza a resposta de qualquer provedor, com
  `text`, `provider`, `model`, `input_tokens`, `output_tokens` e `cost`.
- `PRICING` e `call_cost(model, input_tokens, output_tokens)`: preço por token
  de cada modelo e o custo de uma chamada.
- `openai_client()`, `anthropic_client()` e `google_client()`: clientes criados
  só na primeira chamada e reaproveitados depois. Importar o módulo não exige
  chave nem rede.
- `generate_openai`, `generate_anthropic` e `generate_google`: um adaptador por
  provedor. Cada um recebe `(prompt, model)` e devolve um `Completion`.
  - A Anthropic exige um limite de saída, definido em
    `ANTHROPIC_MAX_TOKENS = 1024`. Com 256, respostas longas eram cortadas e
    reprovavam no controle de qualidade.
  - O Google cobra os tokens de "thinking" como saída. Por isso eles entram na
    contagem de saída antes do cálculo do custo.
- `PROVIDERS`: mapeia o nome do provedor para o adaptador, para que quem chama
  use `PROVIDERS[provider](prompt, model)`.

**[main.py](src/model_router/main.py)** envia o prompt "Give one practical tip
for writing maintainable Python." ao modelo barato de cada provedor. Para cada
um, mostra modelo, tokens, custo e os primeiros 80 caracteres da resposta. É
uma forma rápida de conferir se as três chaves funcionam.

**[completion_gate.py](src/model_router/completion_gate.py)** define
`passes_quality_check(result, required_terms)`. A função só retorna `True` se
todos os termos exigidos aparecem no texto da resposta, sem diferenciar
maiúsculas de minúsculas.

**[llm_completion_router.py](src/model_router/llm_completion_router.py)** faz o
roteamento por qualidade.

- `choose_tier(prompt)` retorna `"premium"` se o prompt contém alguma das
  `HARD_KEYWORDS` (`analyze`, `debug`, `design`, `prove`, `refactor`,
  `strategize`) ou tem mais de 500 caracteres. Senão, retorna `"cheap"`.
- `FALLBACKS` define a ordem dos candidatos em cada nível:

  | Ordem | Nível barato | Nível premium |
  | --- | --- | --- |
  | 1 | OpenAI `gpt-5.6-luna` | OpenAI `gpt-5.6-sol` |
  | 2 | Anthropic `claude-haiku-4-5` | Anthropic `claude-opus-4-8` |
  | 3 | Google `gemini-3.5-flash-lite` | Google `gemini-3.6-flash` |

- `route(prompt, required_terms)` escolhe o nível e chama os candidatos em
  ordem. Retorna a primeira resposta aprovada, então os candidatos seguintes
  (possivelmente mais caros) não são chamados. Se uma resposta reprova, passa
  para o próximo candidato **do mesmo nível**: o roteador nunca desce de
  premium para barato. Se todos reprovam, lança `RuntimeError`.
- Este roteador não trata exceções. Um erro de API de qualquer provedor (chave
  ausente, limite de taxa, indisponibilidade) interrompe a requisição inteira.

**[resilient.py](src/model_router/resilient.py)** tem um `route` com a mesma
lógica de níveis e candidatos. A diferença é que uma exceção do provedor conta
como mais um candidato reprovado: ela é registrada e o roteador segue para o
próximo modelo. Se todos falham, o `RuntimeError` lista cada candidato com o
motivo da falha e mantém o último erro de API encadeado, para não perder o
traceback.

## llm_costs — chatbot com medidor de custo

Um chatbot de suporte da empresa fictícia "Helios Cloud", feito em Flask. Cada
resposta volta com um medidor que mostra tokens de entrada, tokens em cache,
tokens de saída e custo. Todas as chamadas são gravadas em `spend.jsonl` para
gerar métricas agregadas.

O modelo é o `gpt-5.6-sol`, definido em [llm.py](src/llm_costs/llm.py). Só é
preciso ter `OPENAI_API_KEY`.

### Subir o servidor e usar no browser

1. Na pasta `model_router`, suba o servidor:

   ```bash
   uv run python -m llm_costs.server
   ```

   Ele escuta na porta 3000. Para usar outra porta:
   `PORT=8000 uv run python -m llm_costs.server`.

2. Abra http://localhost:3000/ no browser.

3. Digite seu nome, escreva uma pergunta (ou clique em uma das sugestões) e
   envie. Abaixo de cada resposta aparecem o modelo, os tokens e o custo da
   chamada.

4. Para parar o servidor, use `Ctrl+C` no terminal.

Para conferir se o servidor está no ar sem abrir o browser:

```bash
curl localhost:3000/health
```

### Gerar tráfego e ver as métricas

Com o servidor rodando, em outro terminal na pasta `model_router`:

```bash
uv run python -m llm_costs.main
```

O script espera o servidor responder, zera o log de gastos, envia a primeira
mensagem da conversa "Elena" do [workload.json](workload.json) e mostra a
resposta e o medidor. Ele lê o `workload.json` da pasta atual, por isso precisa
rodar a partir de `model_router`.

As métricas agregadas de todas as chamadas desde o último reset ficam em
http://localhost:3000/metrics.

### Rotas do servidor

| Método | Rota | O que faz |
| --- | --- | --- |
| `GET` | `/` | Página do chat |
| `GET` | `/health` | Retorna `{"status": "ok"}` |
| `POST` | `/api/chats` | Cria uma conversa. Corpo: `{"name": "..."}` |
| `POST` | `/api/chats/<chat_id>/messages` | Envia uma mensagem. Corpo: `{"message": "..."}`. Retorna a resposta e o medidor |
| `GET` | `/metrics` | Custo total, custo por modelo, tokens e média de tokens de entrada por turno |
| `POST` | `/metrics/reset` | Zera o `spend.jsonl` |

As conversas ficam só na memória e se perdem quando o servidor para. O
`spend.jsonl` é gravado na pasta de onde o servidor foi iniciado e guarda os
números de cada chamada, sem o texto da resposta.

### Código

- [server.py](src/llm_costs/server.py): rotas Flask e conversas em memória.
- [assistant.py](src/llm_costs/assistant.py): monta a resposta da API com o
  texto, o modelo e o medidor.
- [llm.py](src/llm_costs/llm.py): o único ponto que chama a OpenAI. Converte a
  resposta em `Completion` e grava no log.
- [prompts.py](src/llm_costs/prompts.py): monta a entrada com um cabeçalho
  (horário, cliente, conversa), a política de suporte de
  [data/policy.md](src/llm_costs/data/policy.md) e as regras do assistente.
- [cost_layer.py](src/llm_costs/cost_layer.py): preços por modelo, cálculo do
  custo considerando tokens em cache e escrita de cache, e `meter_for`, que
  resume as chamadas de uma resposta.
- [spend_log.py](src/llm_costs/spend_log.py): grava, lê, zera e resume o
  `spend.jsonl`.

## token_budget — orçamento de tokens

Três scripts que reduzem o gasto com tokens de entrada e de saída. Todos usam
`gpt-5.6-luna`.

```bash
uv run python -m token_budget.measure
uv run python src/token_budget/output-token-cost.py
uv run python src/token_budget/control-token.py
```

Os dois últimos têm hífen no nome, por isso são chamados pelo caminho do
arquivo e não com `-m`.

- [measure.py](src/token_budget/measure.py): conta os tokens do histórico do
  chat com `tiktoken` e corta as mensagens mais antigas até caber em
  `MAX_HISTORY_TOKENS = 30`. Mostra os tokens economizados e envia o histórico
  cortado ao modelo.
- [output-token-cost.py](src/token_budget/output-token-cost.py): compara os
  tokens de saída de uma análise em texto livre com os de um resumo estruturado
  (`TicketSummary`, com Pydantic) do mesmo ticket de suporte.
- [control-token.py](src/token_budget/control-token.py): a mesma comparação,
  mas o resumo estruturado tem `max_output_tokens=120`. O script falha com erro
  claro se a resposta vier incompleta ou com campos vazios.

## response_caching — cache de respostas

Cache feito pela própria aplicação: a chave é o hash SHA-256 de modelo +
prompt. Um prompt repetido devolve a resposta guardada, sem chamar a API e sem
custo. Todos os scripts usam `gpt-5.6-luna`.

```bash
uv run python -m response_caching.simple_call
uv run python -m response_caching.resp_caching
uv run python -m response_caching.app_resp_caching
```

- [simple_call.py](src/response_caching/simple_call.py): calcula o custo de uma
  chamada a partir de um uso de exemplo. Não chama a API, mas ainda exige
  `OPENAI_API_KEY` definida, porque cria o cliente ao ser importado.
- [resp_caching.py](src/response_caching/resp_caching.py): etapa intermediária.
  Guarda a resposta no cache, mas ainda não consulta o cache antes de chamar a
  API, então toda chamada é um "miss". Envia só o primeiro prompt.
- [app_resp_caching.py](src/response_caching/app_resp_caching.py): versão
  completa. Envia cinco prompts com repetições e mostra HIT ou MISS em cada um,
  as chamadas feitas, as chamadas evitadas, o gasto real e a economia estimada.

## optimize_caching — cache de prompt

Cache feito pelo provedor. Um prefixo longo e estável (uma política com 179
regras) é enviado antes de cada pergunta. Os scripts mostram, por requisição,
quantos tokens foram escritos no cache, lidos do cache e cobrados normalmente.
Todos usam `gpt-5.6-luna`.

```bash
uv run python -m optimize_caching.optimize
uv run python -m optimize_caching.Implicit_caching
uv run python -m optimize_caching.implicit_caching_final
```

Cada execução gera um `RUN_ID` novo e o coloca no início do prefixo, para que
uma execução não aproveite o cache da anterior.

- [optimize.py](src/optimize_caching/optimize.py): confere que os prefixos do
  experimento implícito e do explícito são diferentes e mostra o uso de um
  exemplo. Não chama a API, mas exige `OPENAI_API_KEY` definida.
- [Implicit_caching.py](src/optimize_caching/Implicit_caching.py): envia três
  perguntas com cache implícito (só `prompt_cache_key`) e depois com cache
  explícito (`prompt_cache_breakpoint` no bloco da política).
- [implicit_caching_final.py](src/optimize_caching/implicit_caching_final.py):
  o mesmo experimento, somando o uso de cada modo. No fim, compara as unidades
  de entrada cobradas pelo cache implícito, pelo explícito e sem cache. Uma
  unidade é um token comum: a escrita no cache custa 1,25 e a leitura, 0,10.

### Chatbot de base para otimizar

A pasta também tem uma cópia do chatbot [llm_costs](#llm_costs--chatbot-com-medidor-de-custo):
mesmo servidor Flask, mesma página de chat, mesma política de suporte e mesmo
modelo (`gpt-5.6-sol`). Ela é o ponto de partida para aplicar o cache de prompt
a uma aplicação real.

Nesta versão inicial o cache quase não funciona. Em
[prompt.py](src/optimize_caching/prompt.py), a mensagem `developer` começa com
um cabeçalho que muda a cada requisição (horário atual, nome do cliente, id da
conversa e um UUID aleatório) e só depois vem a política longa. O cache do
provedor reaproveita apenas o início idêntico do prompt, então o cabeçalho
variável impede que a política seja lida do cache. As regras do assistente
também pedem respostas longas, o que aumenta os tokens de saída.

O [main.py](src/optimize_caching/main.py) mede esse efeito. Ele repete a
conversa "Elena" do [workload.json](workload.json) e, para cada turno, mostra os
tokens de entrada (e quantos vieram do cache), os tokens de saída, o custo e se
a resposta citou o fato da política que o turno exige. No fim, imprime um
perfil com o total de chamadas, os tokens, a média de entrada por turno, o
custo e o turno mais caro.

Para rodar, use dois terminais na pasta `model_router`:

```bash
uv run python -m optimize_caching.server   # terminal 1: sobe o servidor
uv run python -m optimize_caching.main     # terminal 2: gera o tráfego e mostra o perfil
```

O servidor escuta na porta 3000 (ou na porta de `PORT`), e o chat fica em
http://localhost:3000/. Só é preciso ter `OPENAI_API_KEY`. O `main.py` zera o
`spend.jsonl` antes de começar e lê o `workload.json` da pasta atual.

Arquivos:

- [server.py](src/optimize_caching/server.py),
  [assistant.py](src/optimize_caching/assistant.py),
  [llm.py](src/optimize_caching/llm.py),
  [cost_layer.py](src/optimize_caching/cost_layer.py),
  [spend_log.py](src/optimize_caching/spend_log.py),
  [templates/chat.html](src/optimize_caching/templates/chat.html) e
  [data/policy.md](src/optimize_caching/data/policy.md): iguais aos do
  llm_costs, mudando só os imports de `llm_costs.*` para
  `optimize_caching.*` (o `cost_layer.py` também passa os
  argumentos de `calculate_cost` por nome). As rotas são as mesmas da
  [tabela do llm_costs](#rotas-do-servidor).
- [prompt.py](src/optimize_caching/prompt.py): monta a entrada com o cabeçalho
  variável antes da política, como descrito acima.
- [main.py](src/optimize_caching/main.py): repete a conversa, confere os fatos
  da política em cada resposta e imprime o perfil de gasto.
- [opt2.py](src/optimize_caching/opt2.py): outra versão do `spend_log.py`, em
  que `summarize` trata o log vazio à parte e soma os tokens em um único laço.
  Nenhum outro módulo usa este arquivo.
