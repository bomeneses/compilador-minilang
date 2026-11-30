import os
import sys

from lexer import Lexer, LexerError
from ast_nodes import format_ast
from parser import Parser, ParserError
from symbol_table import SymbolTable
from semantic_analyzer import SemanticAnalyzer, SemanticError
from optimizer import ASTOptimizer
from tac_generator import TACGenerator
from interpreter import Interpreter, InterpreterRuntimeError

def limpar_tela():
    os.system('cls' if os.name == 'nt' else 'clear')

def executar_compilador(codigo, modo_detalhado=False, nome_fonte="<entrada>"):
    """
    Pipeline do compilador MiniLang (6 Fases):
    1. Léxica
    2. Sintática
    3. Semântica
    4. Otimização (Constant Folding)
    5. Geração de Código Intermediário (TAC)
    6. Execução (Interpretador)
    """
    if modo_detalhado:
        print(f"\n==================================================")
        print(f"   COMPILANDO: {nome_fonte}")
        print(f"==================================================\n")

    try:
        # 1. FASE LÉXICA
        lexer = Lexer(codigo)
        tokens = lexer.tokenize()
        
        if modo_detalhado:
            print("=== 1. FASE LÉXICA ===")
            print(f"Tokens gerados com sucesso ({len(tokens)} tokens).\n")

        # 2. FASE SINTÁTICA
        parser = Parser(tokens)
        ast_original = parser.parse()
        
        if modo_detalhado:
            print("=== 2. FASE SINTÁTICA (AST) ===")
            print("Árvore de Sintaxe Abstrata (AST Original):")
            print(format_ast(ast_original))
            print()

        # 3. FASE SEMÂNTICA
        semantic_analyzer = SemanticAnalyzer()
        symbol_table = semantic_analyzer.analyze(ast_original)
        
        if modo_detalhado:
            print("=== 3. FASE SEMÂNTICA & TABELA DE SÍMBOLOS ===")
            print("Análise semântica concluída sem erros de tipo ou escopo!\n")
            print("Tabela de Símbolos:")
            print(symbol_table.format_table())
            print()

        # 4. FASE DE OTIMIZAÇÃO DA AST
        optimizer = ASTOptimizer()
        ast_otimizada = optimizer.optimize(ast_original)
        
        if modo_detalhado:
            print("=== 4. FASE DE OTIMIZAÇÃO DA AST ===")
            print(f"Otimização concluída! {optimizer.optimizations_count} simplificação(ões) aplicada(s).\n")
            print("AST Otimizada (pós Constant Folding):")
            print(format_ast(ast_otimizada))
            print()

        # 5. FASE DE GERAÇÃO DE CÓDIGO INTERMEDIÁRIO (TAC)
        tac_generator = TACGenerator()
        instrucoes_tac = tac_generator.generate(ast_otimizada)
        
        if modo_detalhado:
            print("=== 5. FASE DE GERAÇÃO DE CÓDIGO INTERMEDIÁRIO (TAC) ===")
            print("Código de Três Endereços (TAC):\n")
            print(tac_generator.format_tac())
            print()

        # 6. FASE DE EXECUÇÃO
        if modo_detalhado:
            print("=== 6. FASE DE EXECUÇÃO DO PROGRAMA ===")
            print("Executando o código MiniLang...\n")
        else:
            print("\n--- SAÍDA DO PROGRAMA ---")
            
        interpreter = Interpreter()
        interpreter.execute(ast_otimizada)
        
        if modo_detalhado:
            print("\nExecução finalizada com sucesso!")
            print(f"Estado final da memória de variáveis: {interpreter.env}\n")
        else:
            print("-------------------------")

    except (LexerError, ParserError, SemanticError, InterpreterRuntimeError) as e:
        print(f"\n❌ {e}\n")
    except Exception as e:
        print(f"\n❌ [Erro Inesperado]: {e}\n")

def selecionar_modo():
    limpar_tela()
    print("==================================================")
    print("      COMPILADOR MINILANG - MODO DE EXIBIÇÃO      ")
    print("==================================================")
    print("Escolha como deseja visualizar a compilação:\n")
    print(" [1] Modo Simples")
    print("     Exibe apenas os resultados dos comandos 'escreva'")
    print("     e mensagens de erro.\n")
    print(" [2] Modo Detalhado")
    print("     Exibe o pipeline completo com todas as 6 fases do")
    print("     compilador (Tokens Léxicos, AST, Tabela de Símbolos,")
    print("     AST Otimizada, Código Intermediário TAC e Execução).")
    print("==================================================")
    
    while True:
        opcao = input("Opção [1 ou 2]: ").strip()
        if opcao == "1":
            return False
        elif opcao == "2":
            return True
        print("Opção inválida! Digite 1 para Modo Simples ou 2 para Detalhado.")

def abrir_terminal_interativo(modo_detalhado):
    limpar_tela()
    print("==================================================")
    print("           TERMINAL INTERATIVO MINILANG           ")
    print("==================================================")
    print("Instruções: ")
    print("- Digite ou cole seu código MiniLang abaixo.")
    print("- Para EXECUTAR, basta pressionar ENTER em uma linha vazia.")
    print("==================================================\n")
    
    linhas = []
    num_linha = 1
    
    while True:
        try:
            prompt = f"{num_linha:3d} | "
            linha = input(prompt)
            if linha.strip() == "" and len(linhas) > 0:
                break
            linhas.append(linha)
            num_linha += 1
        except EOFError:
            break
            
    codigo_completo = "\n".join(linhas)
    
    if not codigo_completo.strip():
        print("\nNenhum código foi inserido.")
        input("\nPressione ENTER para voltar ao menu...")
        return

    limpar_tela()
    print("==================================================")
    print("               EXECUTANDO CÓDIGO                  ")
    print("==================================================")
    executar_compilador(codigo_completo, modo_detalhado, nome_fonte="<Terminal Interativo>")
    input("\nPressione ENTER para continuar...")

def executar_arquivo_fixo(modo_detalhado):
    limpar_tela()
    nome_arquivo = "codigo_minilang.ml"
    
    if not os.path.exists(nome_arquivo):
        print(f"❌ Erro: O arquivo '{nome_arquivo}' não foi encontrado.")
        input("\nPressione ENTER para continuar...")
        return
        
    with open(nome_arquivo, "r", encoding="utf-8") as f:
        codigo = f.read()

    executar_compilador(codigo, modo_detalhado, nome_fonte=nome_arquivo)
    input("\nPressione ENTER para continuar...")

def main():
    modo_detalhado = selecionar_modo()
    
    while True:
        limpar_tela()
        nome_modo = "Detalhado" if modo_detalhado else "Simples"
        print("==================================================")
        print(f"      MENU PRINCIPAL (Modo Atual: {nome_modo})")
        print("==================================================")
        print(" [1] Abrir Terminal MiniLang")
        print(" [2] Executar Arquivo codigo_minilang.ml")
        print(" [3] Alterar Modo de Exibição")
        print(" [4] Sair")
        print("==================================================")
        
        opcao = input("Escolha uma opção: ").strip()
        
        if opcao == "1":
            abrir_terminal_interativo(modo_detalhado)
        elif opcao == "2":
            executar_arquivo_fixo(modo_detalhado)
        elif opcao == "3":
            modo_detalhado = selecionar_modo()
        elif opcao == "4":
            print("\nObrigado por utilizar o Compilador MiniLang! Até logo.\n")
            sys.exit(0)
        else:
            print("Opção inválida! Tente novamente.")
            input("Pressione ENTER para continuar...")

if __name__ == "__main__":
    main()
