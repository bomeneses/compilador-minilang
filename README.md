# Compilador MiniLang — Projeto A3

Projeto acadêmico de desenvolvimento de um compilador completo para a linguagem imperativa **MiniLang**, contemplando desde a análise léxica até a otimização de código, geração de código intermediário de três endereços (TAC) e interpretação em tempo de execução.

---

## 1. Identificação e Equipe

* **Unidade Curricular**: Teoria da Computação e Compiladores
* **Produto Avaliativo**: Compilador completo da MiniLang

| Integrante | RA / Matrícula | Função na Equipe |
| :--- | :--- | :--- |
| **Ana Priscilla Silva Oliveira** | 1272411739 | Material de Apresentação em Sala |
| **Bianca de Oliveira Meneses** | 1272319042 | Desenvolvimento do Compilador e Relatório Técnico |
| **Felipe Silva Araújo** | 12723118629 | Apresentação em Sala |
| **Márcio Lima Ribeiro** | 1272322001 | Apresentação em Sala |

---

## 2. Visão Geral do Projeto

O **Compilador MiniLang** transforma programas escritos na sintaxe imperativa MiniLang em uma Árvore de Sintaxe Abstrata (AST), valida a coerência lógica e de tipos por meio da Tabela de Símbolos, aplica otimizações de *Constant Folding*, gera Código de Três Endereços (TAC) e executa o código-fonte em tempo de execução através de um interpretador embutido.

### Destaques do Projeto
* **Zero Dependências Externas**: Desenvolvido integralmente em Python 3 utilizando apenas a biblioteca padrão (sem necessidade de instalação de pacotes via `pip`).
* **Terminal Interativo com Numeração de Linhas**: Interface de linha de comando com suporte a digitação e colagem de código em tempo real, exibindo numeração de linhas.
* **Modos de Exibição Selecionáveis**:
  * **Modo Simples**: Exibe apenas os resultados dos comandos `escreva` e eventuais mensagens de erro de compilação.
  * **Modo Detalhado**: Exibe a inspeção técnica de todas as 6 fases do compilador (Tokens Léxicos, AST Original, Tabela de Símbolos, AST Otimizada, Código Intermediário TAC e Execução).
* **Tratamento Rigoroso de Erros**: Erros léxicos, sintáticos, semânticos e de execução são reportados identificando a fase, linha e coluna exatas da ocorrência.

---

## 3. Instruções de Instalação e Execução

### Pré-requisitos
* **Python 3.8+** instalado no sistema operacional.

### Execução via Linha de Comando

1. **Navegar até a pasta do projeto**:
   ```bash
   cd compilador-minilang
   ```

2. **Iniciar o Compilador (Menu Interativo e Terminal)**:
   ```bash
   python main.py
   ```
   *(Em sistemas Linux ou macOS, utilize `python3 main.py`).*

3. **Execução Direta de Arquivos Fonte**:
   ```bash
   python main.py codigo_minilang.ml
   ```

---

## 4. Arquitetura e Fases do Compilador

O pipeline do compilador é dividido em 6 etapas sequenciais e modulares:

1. **Análise Léxica (`lexer.py`)**:
   * Converte o fluxo de caracteres do código-fonte em uma sequência de tokens tipados (`Token`).
   * Descarta comentários de linha única iniciados por `#` e espaços em branco.
   * Rastreia a posição exata (linha e coluna) de cada token.
   * Suporta *lookahead* para operadores compostos (`==`, `<=`, `>=`, `!=`).
   * Dispara a exceção `LexerError` ao identificar caracteres inválidos ou cadeias de caracteres não fechadas.

2. **Análise Sintática (`parser.py` e `ast_nodes.py`)**:
   * Analisa a gramática Livre de Contexto (EBNF) da MiniLang utilizando a técnica de descendente recursivo.
   * Constrói uma Árvore de Sintaxe Abstrata (AST) fortemente tipada e navegável.
   * Resolve a ambiguidade do *dangling else*, associando o `senão` ao bloco `se` mais próximo.
   * Trata a precedência de operadores em 7 níveis distintos (da disjunção `ou` até fatores primários).
   * Dispara a exceção `ParserError` indicando o token esperado versus o encontrado.

3. **Análise Semântica e Tabela de Símbolos (`semantic_analyzer.py` e `symbol_table.py`)**:
   * Gerencia uma **pilha de escopos aninhados** (`SymbolTable`) permitindo declarações globais e locais em blocos.
   * Verifica a declaração prévia de variáveis e impede redeclarações no mesmo escopo.
   * Valida a compatibilidade de tipos em atribuições e operações (`inteiro`, `booleano` e `cadeia`).
   * Garante que as condições das estruturas `se` e `enquanto` sejam estritamente do tipo `booleano`.
   * Anota a AST com os tipos inferidos em cada nó.
   * Dispara a exceção `SemanticError` com a posição exata em caso de incompatibilidade.

4. **Otimização de AST (`optimizer.py`)**:
   * Aplica a técnica de **Constant Folding (Dobramento de Constantes)**:
     * Avalia expressões numéricas constantes em tempo de compilação (ex: `10 + 5 * 2` e converte para `20`).
     * Concatena literais de texto constantes (ex: `"Olá, " + "Mundo"` e converte para `"Olá, Mundo"`).
     * Simplifica expressões booleanas e algébricas neutras (ex: `x + 0` vira `x`, `verdadeiro e x` vira `x`).
   * Realiza a **Eliminação de Código Morto** em estruturas condicionais com constantes conhecidas.

5. **Geração de Código Intermediário TAC (`tac_generator.py`)**:
   * Traduz a AST otimizada em uma lista linear de **Instruções de Três Endereços (Three-Address Code — TAC)**.
   * Utiliza registradores temporários (`t1`, `t2`, ...) e rótulos de salto (`L1`, `L2`, ...) para representar comandos de decisão (`IF_FALSE`), laços (`GOTO`) e operações.

6. **Interpretador em Tempo de Execução (`interpreter.py`)**:
   * Executa o programa navegando diretamente pelos nós da AST.
   * Mantém um ambiente de memória em tempo de execução para armazenamento do estado das variáveis.
   * Suporta comandos de entrada via console (`leia`) e exibição de dados (`escreva`).
   * Dispara a exceção `InterpreterRuntimeError` em casos de divisão ou módulo por zero ou entradas de dados inválidas.

---

## 5. Extensão Implementada: Cadeias de Caracteres

Em conformidade com os requisitos de extensões do Projeto, foi implementada a **Cadeias de Caracteres**:

* **Nova Palavra Reservada**: `cadeia` para declaração de variáveis textuais (`var nome, mensagem: cadeia;`).
* **Categoria Léxica de String (`LITERAL_CADEIA`)**: Reconhecimento de textos delimitados por aspas duplas (`"..."`) com suporte a sequências de escape (`\n`, `\"`, `\\`).
* **Operador de Concatenação (`+`)**: O operador de adição foi estendido no analisador semântico e interpretador para concatenar operandos do tipo `cadeia` (`"Olá, " + nome`).
* **Otimização Dedicada**: Concatenação prévia de literais de texto constantes em tempo de compilação no módulo otimizador.

---

## 6. Estrutura do Repositório

```text
compilador-minilang/
├── .gitignore              # Filtros do Git (ignora __pycache__, logs e arquivos temporários)
├── README.md               # Documentação principal do projeto
├── main.py                 # CLI, menus de exibição e terminal interativo com linhas numeradas
├── lexer.py                # Analisador Léxico
├── parser.py               # Analisador Sintático
├── ast_nodes.py            # Nós da AST e formatador gráfico de árvore
├── symbol_table.py         # Tabela de Símbolos com suporte a escopos aninhados
├── semantic_analyzer.py    # Analisador Semântico e Verificador de Tipos
├── optimizer.py            # Otimizador de AST (Constant Folding e Eliminação de Código Morto)
├── tac_generator.py        # Gerador de Código Intermediário de Três Endereços (TAC)
├── interpreter.py          # Interpretador e Ambiente de Execução da AST
├── codigo_minilang.ml      # Programa de demonstração principal
├── teste1.ml               # Arquivo de teste básico
├── teste_cadeia.ml         # Teste específico da extensão de cadeias
└── fibonacci.txt           # Algoritmo de Fibonacci adaptado para MiniLang
```

---

## 7. Bateria de Testes e Demonstrações

O repositório disponibiliza um arquivo pronto para testes e demonstrações, podendo este ser alterado sempre que necessário:

* **`codigo_minilang.ml`**: Programa de demonstração geral cobrindo variáveis dos tipos `inteiro`, `booleano` e `cadeia`, expressões aritméticas, decisões condicionais `se/senão` e laço `enquanto`.

---

## 8. Declaração de Ferramentas e Uso de IA Generativa

Em conformidade com as diretrizes e rubricas de avaliação da A3:

* **Abordagem de Implementação**: Desenvolvida de forma **manual** em Python 3, sem a utilização de geradores automáticos (como ANTLR, Flex/Bison ou PLY).
* **Uso de IA Generativa**: Ferramentas de IA generativa (Gemini Notebook) foram utilizadas como assistentes de apoio no refinamento de código e formatação da documentação técnica para apresentação. Todos os componentes foram revisados e validados.
