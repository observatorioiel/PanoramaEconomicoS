# Panorama Econômico — Coletores de Indicadores

Conjunto de scripts que coletam indicadores econômicos (IBGE, Banco Central, FGV,
Sistema Indústria, Comex Stat) por **API**, **web scraping** ou **formulário manual**,
e persistem tudo em uma tabela única (`public.indicadores`) no PostgreSQL.

## Sumário

- [Fluxo geral](#fluxo-geral)
- [Camada de persistência](#camada-de-persistência)
- [Enums de apoio](#enums-de-apoio)
- [Coletores via API](#coletores-via-api)
  - [Ibge.py](#ibgepy)
  - [ibc.py](#ibcpy)
- [Coletores via Web Scraping (Selenium)](#coletores-via-web-scraping-selenium)
  - [estoque_efetivo.py](#estoque_efetivopy)
  - [intencao_investir.py](#intencao_investirpy)
  - [perspectiva_emprego_industria.py](#perspectiva_emprego_industriapy)
  - [uci.py](#ucipy)
  - [icei.py](#iceipy)
  - [icc.py](#iccpy)
  - [igpm.py](#igpmpy)
- [Coletor via Web Scraping (requests + BeautifulSoup)](#coletor-via-web-scraping-requests--beautifulsoup)
  - [comex.py](#comexpy)
- [Entrada manual (formulários PyQt5)](#entrada-manual-formulários-pyqt5)
  - [formCub.py → cub.py](#formcubpy--cubpy)
  - [formSaldo.py → saldo_empregados_industria.py](#formsaldopy--saldo_empregados_industriapy)
  - [formComexExp.py / formComexImp.py → pcomex.py](#formcomexexppy--formcomeximppy--pcomexpy)
- [Orquestração (main.py)](#orquestração-mainpy)
- [Problemas conhecidos](#problemas-conhecidos)

---

## Fluxo geral

```mermaid
flowchart TD
    subgraph Fontes["Fontes de dados"]
        API[APIs públicas<br/>IBGE / Banco Central]
        SITE1[Portal Sistema Indústria<br/>Selenium sem login]
        SITE2[Portal FGV extra-ibre<br/>Selenium com login]
        SITE3[Comex Stat<br/>requests + BeautifulSoup]
        USER[Usuário<br/>formulário PyQt5]
    end

    API --> COLETOR[Scripts coletores]
    SITE1 --> COLETOR
    SITE2 --> COLETOR
    SITE3 --> COLETOR
    USER --> FORM[Scripts de formulário]

    COLETOR --> BANCO[banco.py<br/>PIndicadores]
    FORM --> BANCO
    BANCO --> CONFIG[config.py<br/>lê .env]
    CONFIG --> DB[(PostgreSQL<br/>public.indicadores)]

    MAIN[main.py] -.orquestra.-> COLETOR
```

`main.py` hoje só orquestra **6 dos 10 coletores automáticos** (veja
[Problemas conhecidos](#problemas-conhecidos)); os formulários PyQt5 são
executados manualmente pelo usuário, sem passar pelo `main.py`.

---

## Camada de persistência

### banco.py

Classe `PIndicadores`: recebe a string de conexão, abre conexão `psycopg2` e
expõe duas operações usadas por **todos** os coletores.

```mermaid
flowchart LR
    A[PIndicadores.__init__] -->|psycopg2.connect| B[(PostgreSQL)]
    C[inserir date, valor, regiao, tipo] --> B
    D[ultimaData fk_indice, regiao] --> B
    B --> D
```

### config.py

Lê a string de conexão do `.env` (`DATABASE_URL` ou variáveis `DB_*`). Todo
coletor chama `get_db_connection_string()` em vez de hardcodar credenciais.

---

## Enums de apoio

- **`indices.py`** — `Indice`: mapeia cada indicador econômico (CUB, IGPM, ICEI, UCI, etc.) para o `id` numérico usado na coluna `ind_indices`.
- **`regiao.py`** — `Regiao`: mapeia `brasil` / `goias` / `goiania` para o `id` usado na coluna `ind_regiao`.

Ambos são usados por praticamente todo script como "dicionário" de chaves.

---

## Coletores via API

### Ibge.py

Consome 4 séries da API SIDRA/IBGE, normaliza a região e insere o que for novo.

```mermaid
flowchart TD
    A[Início mibge] --> B[Monta dict de URLs<br/>4 indicadores IBGE]
    B --> C{Para cada URL}
    C --> D[GET na API SIDRA]
    D --> E[Parse JSON]
    E --> F[organizarRegiao<br/>normaliza nome da região]
    F --> G[Acumula em valores_desejados]
    G --> C
    C --> H[Conecta no banco<br/>PIndicadores]
    H --> I{Para cada valor}
    I --> J[ultimaData no banco]
    J --> K{Data nova e<br/>valor válido?}
    K -->|sim| L[inserir]
    K -->|não| M[Log: já existe / valor nulo]
    L --> I
    M --> I
```

### ibc.py

Consome a série do IBC-Br no Banco Central e calcula a variação percentual
entre os dois últimos pontos antes de inserir.

```mermaid
flowchart TD
    A[Início mibc] --> B[GET API Banco Central<br/>série 24364]
    B --> C[Pega os 3 últimos pontos]
    C --> D[Calcula variação %<br/>entre o último e o penúltimo]
    D --> E[Conecta no banco]
    E --> F[ultimaData índice atividade econômica]
    F --> G{Data já existe?}
    G -->|não| H[inserir]
    G -->|sim| I[Log: dado existente]
```

---

## Coletores via Web Scraping (Selenium)

Estes 4 scripts acessam o mesmo portal (`indicadores.sistemaindustria.com.br`),
sem autenticação, apenas navegando e lendo elementos por `id`/`XPath`.

### estoque_efetivo.py

```mermaid
flowchart TD
    A[Início mEstoque] --> B[Abre Chrome via Selenium]
    B --> C[Acessa URL do indicador<br/>sistemaindustria.com.br]
    C --> D[Localiza valor e data<br/>por XPath / ID]
    D --> E[driver.quit]
    E --> F[Conecta no banco]
    F --> G[ultimaData]
    G --> H{Data já existe?}
    H -->|não| I[inserir]
    H -->|sim| J[Log: já existente]
```

### intencao_investir.py

Mesmo padrão de `estoque_efetivo.py`, apontando para o indicador
"intenção de investir na indústria" (outro `id` de elemento na mesma página).

```mermaid
flowchart TD
    A[Início mIntencaoInvestir] --> B[Abre Chrome via Selenium]
    B --> C[Acessa página do indicador]
    C --> D[Localiza valor/data<br/>elemento específico do indicador]
    D --> E[driver.quit]
    E --> F[Conecta no banco / ultimaData]
    F --> G{Novo?}
    G -->|sim| H[inserir]
    G -->|não| I[Log: já existe]
```

### perspectiva_emprego_industria.py

Mesmo padrão, para "perspectiva de emprego na indústria".

```mermaid
flowchart TD
    A[Início mPerspectivaEmprego] --> B[Abre Chrome via Selenium]
    B --> C[Acessa página do indicador]
    C --> D[Localiza valor/data]
    D --> E[driver.quit]
    E --> F[Conecta no banco / ultimaData]
    F --> G{Novo?}
    G -->|sim| H[inserir]
    G -->|não| I[Log: já existe]
```

### uci.py

Mesmo padrão, para "utilização da capacidade instalada" (UCI).

```mermaid
flowchart TD
    A[Início mUCI] --> B[Abre Chrome via Selenium]
    B --> C[Acessa página do indicador]
    C --> D[Localiza valor/data]
    D --> E[driver.quit]
    E --> F[Conecta no banco / ultimaData]
    F --> G{Novo?}
    G -->|sim| H[inserir]
    G -->|não| I[Log: já existe]
```

### icei.py

Também acessa o portal Sistema Indústria (sem login), mas precisa clicar em
uma "lupa" antes de conseguir ler a tabela de resultado — um passo extra que
os quatro anteriores não têm.

```mermaid
flowchart TD
    A[Início micei] --> B[Abre Chrome via Selenium]
    B --> C[Acessa página do indicador]
    C --> D[Clica no ícone de lupa<br/>abre detalhe do resultado]
    D --> E[Localiza valor e data por XPath]
    E --> F[Conecta no banco / ultimaData]
    F --> G{Novo?}
    G -->|sim| H[inserir]
    G -->|não| I[Log: já existe]
```

> **Nota:** `icei.py` **não é chamado** por `main.py` (está comentado). Só roda
> se o arquivo for executado diretamente.

### icc.py

Acessa o portal da **FGV** (`extra-ibre.fgv.br`), que exige **login** e
navegação por vários menus até chegar na tabela do indicador dentro de um
`iframe`.

```mermaid
flowchart TD
    A[Início micc] --> B[Abre Chrome via Selenium]
    B --> C[Acessa página de login FGV]
    C --> D[Clica em Login]
    D --> E[Navega menus:<br/>catálogo → sondagem → índice]
    E --> F[Fecha catálogo e marca variação]
    F --> G[Clica em Visualizar resultado]
    G --> H[Muda contexto para o iframe]
    H --> I[Lê tabela linha a linha<br/>monta DataFrame pandas]
    I --> J[driver.quit]
    J --> K[Conecta no banco / ultimaData]
    K --> L{Novo?}
    L -->|sim| M[inserir]
    L -->|não| N[Log: já existe]
```

> **Nota:** `icc.py` também **não é chamado** por `main.py`.

### igpm.py

Mesmo portal e fluxo de login da FGV que `icc.py`, mudando apenas o item de
menu clicado e o índice de destino.

```mermaid
flowchart TD
    A[Início migpm] --> B[Abre Chrome via Selenium]
    B --> C[Acessa página de login FGV]
    C --> D[Login + navega menus específicos do IGP-M]
    D --> E[Muda para iframe / lê tabela]
    E --> F[driver.quit]
    F --> G[Conecta no banco / ultimaData]
    G --> H{Novo?}
    H -->|sim| I[inserir]
    H -->|não| J[Log: já existe]
```

> **Nota:** `igpm.py` também **não é chamado** por `main.py`.

---

## Coletor via Web Scraping (requests + BeautifulSoup)

### comex.py

Diferente dos anteriores, não usa Selenium: baixa o HTML do Comex Stat com
`requests`, acha a URL da página de destino dentro de um JSON embutido no
HTML, faz o parsing com `BeautifulSoup` e extrai uma série JSON também
embutida em uma tag `<script>`. Roda o mesmo processo duas vezes (Brasil e
Goiás).

```mermaid
flowchart TD
    A[Início mComex] --> B[cath_dados Brasil]
    B --> B1[GET API comexstat.mdic.gov.br]
    B1 --> B2[BeautifulSoup acha URL da página]
    B2 --> B3[GET na página encontrada]
    B3 --> B4[Extrai % e série JSON<br/>embutida no HTML]
    A --> C[cath_dados Goiás<br/>mesmo processo, outro id]
    B4 --> D[Conecta no banco]
    C --> D
    D --> E[ultimaData importações/exportações<br/>Brasil]
    E --> F{Novo?}
    F -->|sim| G[inserir import + export Brasil]
    F -->|não| H[Log: já existente]
    G --> I[ultimaData importações/exportações<br/>Goiás]
    H --> I
    I --> J{Novo?}
    J -->|sim| K[inserir import + export Goiás]
    J -->|não| L[Log: já existente]
```

> **Nota:** `comex.py` também **não é chamado** por `main.py` (a chamada está
> comentada como `# mComex()`).

---

## Entrada manual (formulários PyQt5)

Estes scripts não coletam nada automaticamente — abrem uma janela onde uma
pessoa digita os valores (geralmente lidos manualmente de um boletim/relatório
oficial) e o formulário grava direto no banco.

### formCub.py → cub.py

```mermaid
flowchart TD
    A[Usuário abre formCub.py] --> B[Preenche valor, mensal,<br/>anual, data]
    B --> C[Clica em salvar]
    C --> D[cub.dadosCub]
    D --> E[Conecta no banco]
    E --> F[4x inserir<br/>cub + variações mensal/anual/acumulado]
```

### formSaldo.py → saldo_empregados_industria.py

```mermaid
flowchart TD
    A[Usuário abre formSaldo.py] --> B[Preenche valor Brasil,<br/>valor Goiás, data]
    B --> C[Clica em salvar]
    C --> D[saldoIndustria]
    D --> E[Conecta no banco]
    E --> F[2x inserir<br/>Brasil + Goiás]
```

### formComexExp.py / formComexImp.py → pcomex.py

Os dois formulários são praticamente idênticos (mesmo layout, mesmos campos),
diferindo apenas no índice (`Indice.exportacoes` vs `Indice.importacoes`) que
passam para `pcomex.py`.

```mermaid
flowchart TD
    A[Usuário abre form Comex Exp/Imp] --> B[Preenche data,<br/>valor Brasil, valor Goiás]
    B --> C[Clica em salvar]
    C --> D[pcomex data, indice, brasil, goias]
    D --> E[Conecta no banco]
    E --> F[2x inserir<br/>Brasil + Goiás]
```

> `teste.py` é uma cópia de `formCub.py` — parece um rascunho/teste esquecido
> no projeto. Ver [Problemas conhecidos](#problemas-conhecidos).

---

## Orquestração (main.py)

```mermaid
flowchart TD
    A[main] --> B[atualizarBanco]
    B --> C[mEstoque]
    C --> D[mibc]
    D --> E[mibge]
    E --> F[mIntencaoInvestir]
    F --> G[mPerspectivaEmprego]
    G --> H[mUCI]
```

`comex`, `icei`, `igpm` e `icc` estão importados/chamados como comentário no
`main.py` — ou seja, hoje **não** fazem parte da atualização automática.

---

## Problemas conhecidos

Vale registrar (e idealmente corrigir) enquanto o projeto ainda está sendo
organizado para o git:

1. **Execução dupla ao importar.** `Ibge.py`, `ibc.py`, `icc.py`, `icei.py`,
   `igpm.py`, `intencao_investir.py`, `perspectiva_emprego_industria.py`,
   `estoque_efetivo.py` e `uci.py` chamam a própria função principal
   (`mibge()`, `mibc()`, etc.) **no nível do módulo**, fora de um
   `if __name__ == "__main__":`. Isso significa que ao importar, por exemplo,
   `mIntencaoInvestir` em `main.py`, a função já roda uma vez durante o
   `import`, e roda de novo quando `main.py` chama `mIntencaoInvestir()`
   explicitamente — ou seja, cada coletor importado por `main.py` está
   executando **duas vezes** por rodada.
2. **Coletores fora do fluxo principal.** `comex.py`, `icei.py`, `igpm.py` e
   `icc.py` existem e funcionam, mas não são chamados por `main.py` (estão
   comentados). Se isso for intencional, vale um comentário explicando o
   motivo; se não for, é fácil de esquecer de reativar.
3. **`teste.py`** parece um arquivo de teste/rascunho idêntico a
   `formCub.py` — candidato a remoção antes do primeiro commit.
4. **Credenciais do banco:** já resolvido — veja `config.py`, `.env` e
   `.env.example` na raiz do projeto.
