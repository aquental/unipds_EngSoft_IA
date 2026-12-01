# UNIPDS — Engenharia de Software em IA Aplicada

Repositório de exemplos práticos desenvolvidos para a disciplina de Engenharia de Software em IA Aplicada (UniPDS).

Cada exemplo é um projeto autocontido, com dependências e instruções próprias na sua pasta.

## Exemplos

| Exemplo | Descrição | Tecnologia |
|---------|-----------|------------|
| [exemplo-00](./exemplo-00/) | Classificação de clientes com rede neural (premium / medium / basic) | Node.js, TensorFlow.js |
| [model_router](./model_router/) | Controle de custo de chamadas a LLMs: roteamento entre provedores, medição de tokens e custo, orçamento de tokens, cache de respostas e cache de prompt | Python, OpenAI, Anthropic, Google GenAI, Flask |
| [augmented-generation](./augmented-generation/) | RAG (geração aumentada por recuperação) com busca semântica por embeddings | Python, OpenAI, NumPy |

### model_router

O [model_router](./model_router/) reúne cinco projetos Python independentes:

| Projeto | O que mostra |
|---------|--------------|
| `model_router` | Escolhe um nível de modelo (barato ou premium) e tenta os provedores até uma resposta passar no controle de qualidade |
| `llm_costs` | Chatbot de suporte com interface web que mostra tokens e custo de cada resposta |
| `token_budget` | Corte do histórico do chat e saída estruturada para gastar menos tokens |
| `response_caching` | Cache da aplicação que evita repetir chamadas para o mesmo prompt |
| `optimize_caching` | Cache de prompt do provedor, implícito e explícito, e um chatbot de base para otimizar o cache |

Os detalhes de cada projeto estão no [README do model_router](./model_router/README.md).

### augmented-generation

O [augmented-generation](./augmented-generation/) monta um sistema RAG passo a
passo, em [src/RAG/](./augmented-generation/src/RAG/): carrega documentos
Markdown, gera um embedding para cada um com `text-embedding-3-small`, busca os
documentos mais parecidos com a pergunta por similaridade de cosseno e pede ao
`gpt-3.5-turbo` uma resposta baseada só nesses documentos.

| Arquivo | O que é |
|---------|---------|
| `01.RAG-Project.py` | Exemplo completo, com a base de conhecimento de uma empresa em `knowledge/` (políticas, benefícios, escritórios e o produto Nexus) |
| `01.RAG-Project-Raw.py` | O mesmo exemplo só com a estrutura das funções, para preencher em aula. Não roda como está |
| `02. Exercise.py` | Exercício: um RAG para uma livraria, com a base em `bookstore_knowledge/` e TODOs em cada função |
| `03.Exercise Solution.py` | Solução do exercício |

## Requisitos

- **exemplo-00:** Node.js >= 18 e < 23, e npm.
- **model_router:** Python 3.12.6 ou mais novo, [uv](https://docs.astral.sh/uv/)
  e chaves de API. `OPENAI_API_KEY` serve para todos os projetos. O projeto
  `model_router` também usa `ANTHROPIC_API_KEY` e `GEMINI_API_KEY`.
- **augmented-generation:** Python 3.15.2 ou mais novo, uv e `OPENAI_API_KEY`.

## Como executar

### Exemplos Node.js

Entre na pasta do exemplo e execute:

```bash
npm install
npm start
```

### model_router

Crie um arquivo `.env` com as chaves de API na pasta `model_router` e rode os
módulos a partir dela:

```bash
cd model_router
uv sync
uv run --env-file .env python -m model_router.main
```

O `uv run` não carrega o `.env` sozinho, por isso o `--env-file`. O
[README do model_router](./model_router/README.md#configuração) mostra outras
formas de carregar o `.env` e os comandos de cada projeto.

### augmented-generation

Crie um arquivo `.env` com `OPENAI_API_KEY=sk-...` na pasta
`augmented-generation`. Os scripts carregam esse arquivo sozinhos, com
`python-dotenv`. Depois rode a partir da pasta:

```bash
cd augmented-generation
uv run --no-project --with-requirements requirements.txt python src/RAG/01.RAG-Project.py
uv run --no-project --with-requirements requirements.txt python "src/RAG/03.Exercise Solution.py"
```

As dependências estão no `requirements.txt`, não no `pyproject.toml`, por isso
o `--with-requirements`. O `--no-project` é necessário porque o projeto ainda
não tem o pacote `src/augmented_generation` que o `pyproject.toml` espera, e o
`uv run` falha ao tentar instalá-lo. Os nomes de arquivo com espaço precisam
de aspas.

## Licença

MIT
