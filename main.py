import sys
import os
from lexer import Lexer, LexerError
from parser import Parser, ParserError
from semantic_analyzer import SemanticAnalyzer, SemanticError
from optimizer import ASTOptimizer
from tac_generator import TACGenerator
from interpreter import Interpreter, InterpreterRuntimeError
from ast_nodes import format_ast

def main():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    arquivo_fonte = os.path.join(base_dir, "teste1.ml")

    try:
        with open(arquivo_fonte, "r", encoding="utf-8") as f:
            code = f.read()

        print("========================================")
        print("      COMPILADOR MINILANG - ETAPA 4     ")
        print("========================================\n")

        # 1. FASE LÉXICA
        print("=== 1. FASE LÉXICA ===")
        lexer = Lexer(code)
        tokens = lexer.tokenize()
        print(f"Tokens gerados com sucesso ({len(tokens)} tokens).\n")

        # 2. FASE SINTÁTICA
        print("=== 2. FASE SINTÁTICA (AST) ===")
        parser = Parser(tokens)
        ast = parser.parse()
        print("Árvore de Sintaxe Abstrata (AST Original):\n")
        print(format_ast(ast))
        print("\n" + "=" * 40 + "\n")

        # 3. FASE SEMÂNTICA
        print("=== 3. FASE SEMÂNTICA & TABELA DE SÍMBOLOS ===")
        analyzer = SemanticAnalyzer()
        symbol_table = analyzer.analyze(ast)
        print("Análise semântica concluída sem erros de tipo ou escopo!\n")
        print("Tabela de Símbolos:")
        print(symbol_table.format_table())
        print("\n" + "=" * 40 + "\n")

        # 4. FASE DE OTIMIZAÇÃO
        print("=== 4. FASE DE OTIMIZAÇÃO DA AST ===")
        optimizer = ASTOptimizer()
        optimized_ast = optimizer.optimize(ast)
        print(f"Otimização concluída! {optimizer.optimizations_count} simplificação(ões) aplicada(s).\n")
        print("AST Otimizada (pós Constant Folding):")
        print(format_ast(optimized_ast))
        print("\n" + "=" * 40 + "\n")

        # 5. FASE DE GERAÇÃO DE CÓDIGO (TAC)
        print("=== 5. FASE DE GERAÇÃO DE CÓDIGO INTERMEDIÁRIO (TAC) ===")
        tac_gen = TACGenerator()
        tac_instructions = tac_gen.generate(optimized_ast)
        print("Código de Três Endereços (TAC):\n")
        print(tac_gen.format_tac())
        print("\n" + "=" * 40 + "\n")

        # 6. FASE DE EXECUÇÃO / INTERPRETADOR
        print("=== 6. FASE DE EXECUÇÃO DO PROGRAMA ===")
        print("Executando o código MiniLang...\n")
        interpreter = Interpreter()
        interpreter.execute(optimized_ast)
        print("\nExecução finalizada com sucesso!")
        print(f"Estado final da memória de variáveis: {interpreter.env}")

    except FileNotFoundError:
        print(f"Erro: Arquivo '{arquivo_fonte}' não encontrado.")
    except LexerError as e:
        print(f"\n❌ {e}")
    except ParserError as e:
        print(f"\n❌ {e}")
    except SemanticError as e:
        print(f"\n❌ {e}")
    except InterpreterRuntimeError as e:
        print(f"\n❌ {e}")

if __name__ == "__main__":
    main()
