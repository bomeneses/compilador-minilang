# ==================================================
# MÓDULO 3B: ANALISADOR SEMÂNTICO
# ==================================================

from symbol_table import SymbolTable
from ast_nodes import (
    ProgramNode, VarDeclNode, BlockNode, AssignNode,
    IfNode, WhileNode, ReadNode, WriteNode,
    BinaryOpNode, UnaryOpNode, VarNode, IntLiteralNode, BoolLiteralNode, StringLiteralNode
)


class SemanticError(Exception):
    def __init__(self, message, line, col):
        self.message = message
        self.line = line
        self.col = col
        super().__init__(f"[Erro Semântico] Linha {line}, Coluna {col}: {message}")


class SemanticAnalyzer:
    def __init__(self):
        self.symbol_table = SymbolTable()

    def analyze(self, ast_root):
        """Ponto de entrada para a análise semântica."""
        self.visit(ast_root)
        return self.symbol_table

    def visit(self, node):
        """Despachante recursivo para visitar cada nó da AST."""
        if node is None:
            return None

        method_name = f"visit_{node.__class__.__name__}"
        visitor = getattr(self, method_name, self.generic_visit)
        return visitor(node)

    def generic_visit(self, node):
        raise NotImplementedError(f"Método de visita não implementado para {node.__class__.__name__}")

    # --- VISITA AOS NÓS DA AST ---

    def visit_ProgramNode(self, node):
        for var_decl in node.var_decls:
            self.visit(var_decl)
        if node.body:
            self.visit(node.body)

    def visit_VarDeclNode(self, node):
        for var_name in node.vars:
            success = self.symbol_table.define(var_name, node.var_type, node.line, node.col)
            if not success:
                raise SemanticError(
                    f"Variável '{var_name}' já declarada neste escopo.",
                    node.line, node.col
                )

    def visit_BlockNode(self, node):
        self.symbol_table.enter_scope()
        for stmt in node.statements:
            self.visit(stmt)
        self.symbol_table.exit_scope()

    def visit_AssignNode(self, node):
        sym = self.symbol_table.lookup(node.var_name)
        if not sym:
            raise SemanticError(
                f"Variável '{node.var_name}' não declarada.",
                node.line, node.col
            )

        expr_type = self.visit(node.expr)
        if expr_type != sym.var_type:
            raise SemanticError(
                f"Incompatibilidade de tipos na atribuição para '{node.var_name}'. "
                f"Esperado '{sym.var_type}', mas obteve '{expr_type}'.",
                node.line, node.col
            )

        sym.is_initialized = True

    def visit_IfNode(self, node):
        cond_type = self.visit(node.condition)
        if cond_type != "booleano":
            raise SemanticError(
                f"A condição do 'se' deve ser do tipo 'booleano', mas obteve '{cond_type}'.",
                node.line, node.col
            )

        self.visit(node.then_branch)
        if node.else_branch:
            self.visit(node.else_branch)

    def visit_WhileNode(self, node):
        cond_type = self.visit(node.condition)
        if cond_type != "booleano":
            raise SemanticError(
                f"A condição do 'enquanto' deve ser do tipo 'booleano', mas obteve '{cond_type}'.",
                node.line, node.col
            )

        self.visit(node.body)

    def visit_ReadNode(self, node):
        sym = self.symbol_table.lookup(node.var_name)
        if not sym:
            raise SemanticError(
                f"Variável '{node.var_name}' no comando 'leia' não declarada.",
                node.line, node.col
            )
        sym.is_initialized = True

    def visit_WriteNode(self, node):
        self.visit(node.expr)

    def visit_BinaryOpNode(self, node):
        left_type = self.visit(node.left)
        right_type = self.visit(node.right)
        op = node.op

        # Adição e Concatenação (+)
        if op == '+':
            if left_type == "inteiro" and right_type == "inteiro":
                node.inferred_type = "inteiro"
                return "inteiro"
            elif left_type == "cadeia" or right_type == "cadeia":
                node.inferred_type = "cadeia"
                return "cadeia"
            else:
                raise SemanticError(
                    f"Operador '+' exige operandos numéricos ('inteiro') ou texto ('cadeia'), "
                    f"mas obteve '{left_type}' e '{right_type}'.",
                    node.line, node.col
                )

        # Demais Operadores Aritméticos (-, *, /, %)
        elif op in ('-', '*', '/', '%'):
            if left_type != "inteiro" or right_type != "inteiro":
                raise SemanticError(
                    f"Operador aritmético '{op}' exige operandos do tipo 'inteiro', "
                    f"mas obteve '{left_type}' e '{right_type}'.",
                    node.line, node.col
                )
            node.inferred_type = "inteiro"
            return "inteiro"

        # Operadores Relacionais de Comparação (<, <=, >, >=)
        elif op in ('<', '<=', '>', '>='):
            if left_type != "inteiro" or right_type != "inteiro":
                raise SemanticError(
                    f"Operador relacional '{op}' exige operandos numéricos 'inteiro', "
                    f"mas obteve '{left_type}' e '{right_type}'.",
                    node.line, node.col
                )
            node.inferred_type = "booleano"
            return "booleano"

        # Operadores Relacionais de Igualdade (==, !=)
        elif op in ('==', '!='):
            if left_type != right_type:
                raise SemanticError(
                    f"Operador de igualdade '{op}' exige operandos do mesmo tipo, "
                    f"mas obteve '{left_type}' e '{right_type}'.",
                    node.line, node.col
                )
            node.inferred_type = "booleano"
            return "booleano"

        # Operadores Lógicos (e, ou)
        elif op in ('e', 'ou'):
            if left_type != "booleano" or right_type != "booleano":
                raise SemanticError(
                    f"Operador lógico '{op}' exige operandos do tipo 'booleano', "
                    f"mas obteve '{left_type}' e '{right_type}'.",
                    node.line, node.col
                )
            node.inferred_type = "booleano"
            return "booleano"

        else:
            raise SemanticError(f"Operador binário desconhecido '{op}'.", node.line, node.col)

    def visit_UnaryOpNode(self, node):
        operand_type = self.visit(node.operand)
        op = node.op

        if op == '-':
            if operand_type != "inteiro":
                raise SemanticError(
                    f"Operador unário '-' exige operando do tipo 'inteiro', mas obteve '{operand_type}'.",
                    node.line, node.col
                )
            node.inferred_type = "inteiro"
            return "inteiro"

        elif op in ('não', '!'):
            if operand_type != "booleano":
                raise SemanticError(
                    f"Operador unário 'não' exige operando do tipo 'booleano', mas obteve '{operand_type}'.",
                    node.line, node.col
                )
            node.inferred_type = "booleano"
            return "booleano"

        else:
            raise SemanticError(f"Operador unário desconhecido '{op}'.", node.line, node.col)

    def visit_VarNode(self, node):
        sym = self.symbol_table.lookup(node.name)
        if not sym:
            raise SemanticError(
                f"Variável '{node.name}' não foi declarada.",
                node.line, node.col
            )
        node.inferred_type = sym.var_type
        return sym.var_type

    def visit_IntLiteralNode(self, node):
        node.inferred_type = "inteiro"
        return "inteiro"

    def visit_BoolLiteralNode(self, node):
        node.inferred_type = "booleano"
        return "booleano"

    def visit_StringLiteralNode(self, node):
        node.inferred_type = "cadeia"
        return "cadeia"
