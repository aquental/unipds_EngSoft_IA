# augmented-generation

Exemplos em Python de **RAG** (geração aumentada por recuperação) com busca
semântica. Em vez de pedir ao modelo uma resposta só com o que ele já sabe, o
programa primeiro encontra os documentos mais relevantes para a pergunta e
depois manda esses documentos junto com a pergunta, pedindo uma resposta
baseada **só** neles.

Todo o código está em [src/RAG/](src/RAG/):

| Arquivo | O que é |
| --- | --- |
| [01.RAG-Project.py](src/RAG/01.RAG-Project.py) | Exemplo completo, com a base de conhecimento de uma empresa fictícia em [knowledge/](src/RAG/knowledge/) |
| [01.RAG-Project-Raw.py](src/RAG/01.RAG-Project-Raw.py) | O mesmo exemplo só com a estrutura das funções, para preencher em aula. Não roda como está |
| [02. Exercise.py](<src/RAG/02. Exercise.py>) | Exercício: um RAG para uma livraria, com a base em [bookstore_knowledge/](src/RAG/bookstore_knowledge/) e um `TODO` em cada função |
| [03.Exercise Solution.py](<src/RAG/03.Exercise Solution.py>) | Solução do exercício |

## Como funciona

Os dois programas completos seguem os mesmos passos:

1. **Carregar os documentos.** Cada arquivo `.md` da pasta de conhecimento vira
   um documento, identificado pelo nome do arquivo sem a extensão.
2. **Gerar os embeddings.** Cada documento é convertido em um vetor de 1536
   dimensões com o modelo `text-embedding-3-small` da OpenAI. Os vetores são
   calculados uma vez e guardados em memória, para não repetir a chamada a cada
   pergunta.
3. **Buscar por similaridade.** A pergunta também vira um embedding. O programa
   calcula a similaridade de cosseno entre ela e cada documento, mostra as
   notas e fica com os dois documentos mais parecidos (`top_k = 2`).
4. **Responder.** Os documentos escolhidos entram no prompt como contexto, e o
   `gpt-3.5-turbo` responde à pergunta usando só esse contexto
   (`temperature = 0.7`, `max_tokens = 300`).

A similaridade de cosseno é `(A · B) / (‖A‖ × ‖B‖)`. Quanto mais perto de 1,
mais parecido o documento é com a pergunta. Ela é calculada com NumPy.

### Bases de conhecimento

- [knowledge/](src/RAG/knowledge/) (usada pelo `01.RAG-Project.py`): política
  de trabalho remoto, política de férias, benefícios de saúde, endereços dos
  escritórios e o produto Nexus Cloud Platform. As perguntas de exemplo são
  sobre trabalho remoto, preço do Nexus e benefícios de saúde.
- [bookstore_knowledge/](src/RAG/bookstore_knowledge/) (usada pelo exercício e
  pela solução): livros de ficção científica, de mistério e infantis. As
  perguntas de exemplo pedem um gênero de cada.

Para testar com outros documentos, coloque arquivos `.md` na pasta e mude a
lista `questions` na função `main` do script.

## Configuração

Você precisa de Python 3.15.2 ou mais novo, do [uv](https://docs.astral.sh/uv/)
e de uma chave da OpenAI.

1. Instale as dependências:

   ```bash
   cd augmented-generation
   uv sync
   ```

2. Crie um arquivo `.env` na pasta `augmented-generation`:

   ```
   OPENAI_API_KEY=sk-...
   ```

   Os scripts carregam o `.env` sozinhos, com `python-dotenv`. O `.env` está no
   `.gitignore`. Nunca faça commit dele.

As dependências estão no [pyproject.toml](pyproject.toml). O
[requirements.txt](requirements.txt) tem a mesma lista, para quem preferir
`pip install -r requirements.txt`. Os scripts usam só `openai`,
`python-dotenv` e `numpy`. As outras (`anthropic`, `tiktoken`, `matplotlib` e
`networkx`) fazem parte da lista do curso.

## Como rodar

A partir da pasta `augmented-generation`:

```bash
uv run python src/RAG/01.RAG-Project.py
uv run python "src/RAG/03.Exercise Solution.py"
```

Os nomes com espaço precisam de aspas. Os scripts encontram a pasta de
conhecimento pelo caminho do próprio arquivo, então também podem ser rodados
de outra pasta.

Cada execução chama a API da OpenAI: um embedding por documento, mais um
embedding e uma resposta por pergunta.

### Fazer o exercício

Abra o [02. Exercise.py](<src/RAG/02. Exercise.py>) e complete as funções na
ordem: `load_documents`, `get_embedding`, `cosine_similarity`,
`create_embeddings_cache`, `semantic_search` e `rag_query`. O comentário de
cada `TODO` lista os passos. Depois rode:

```bash
uv run python "src/RAG/02. Exercise.py"
```

Se travar, compare com o [03.Exercise Solution.py](<src/RAG/03.Exercise Solution.py>).
