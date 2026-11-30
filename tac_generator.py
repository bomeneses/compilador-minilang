# ==================================================
# MÓDULO 5: GERADOR DE CÓDIGO DE TRÊS ENDEREÇOS (TAC)
# ==================================================

from ast_nodes import (
    ProgramNode, VarDeclNode, BlockNode, AssignNode, IfNode, WhileNode,
    ReadNode, WriteNode, BinaryOpNode, UnaryOpNode, VarNode,
    IntLiteralNode, BoolLiteralNode, StringLiteralNode
)


class TACGenerator:
    """
    Gerador de Código de Três Endereços (Three-Address Code - TAC).
    Converte a AST em uma lista linear de instruções TAC intermediárias.
    """
    def __init__(self):
        self.instructions = []
        self.temp_count = 0
        self.label_count = 0

    def _new_temp(self):
        self.temp_count += 1
        return f"t{self.temp_count}"

    def _new_label(self):
        self.label_count += 1
        return f"L{self.label_count}"

    def generate(self, node):
        self.instructions = []
        self._visit(node)
        return self.instructions

    def _visit(self, node):
        if node is None:
            return None

        if isinstance(node, ProgramNode):
            self.instructions.append(f"; === INÍCIO DO PROGRAMA: {node.name} ===")
            if node.body:
                self._visit(node.body)
            self.instructions.append("; === FIM DO PROGRAMA ===")
            return None

        elif isinstance(node, BlockNode):
            for stmt in node.statements:
                self._visit(stmt)
            return None

        elif isinstance(node, AssignNode):
            expr_val = self._visit_expr(node.expr)
            self.instructions.append(f"{node.var_name} = {expr_val}")
            return None

        elif isinstance(node, ReadNode):
            self.instructions.append(f"READ {node.var_name}")
            return None

        elif isinstance(node, WriteNode):
            expr_val = self._visit_expr(node.expr)
            self.instructions.append(f"PRINT {expr_val}")
            return None

        elif isinstance(node, IfNode):
            cond_val = self._visit_expr(node.condition)
            label_else = self._new_label()
            label_end = self._new_label()

            if node.else_branch:
                self.instructions.append(f"IF_FALSE {cond_val} GOTO {label_else}")
                self._visit(node.then_branch)
                self.instructions.append(f"GOTO {label_end}")
                self.instructions.append(f"{label_else}:")
                self._visit(node.else_branch)
                self.instructions.append(f"{label_end}:")
            else:
                self.instructions.append(f"IF_FALSE {cond_val} GOTO {label_else}")
                self._visit(node.then_branch)
                self.instructions.append(f"{label_else}:")

            return None

        elif isinstance(node, WhileNode):
            label_start = self._new_label()
            label_end = self._new_label()

            self.instructions.append(f"{label_start}:")
            cond_val = self._visit_expr(node.condition)
            self.instructions.append(f"IF_FALSE {cond_val} GOTO {label_end}")
            self._visit(node.body)
            self.instructions.append(f"GOTO {label_start}")
            self.instructions.append(f"{label_end}:")

            return None

        elif isinstance(node, VarDeclNode):
            return None

        return None

    def _visit_expr(self, node):
        """Retorna o nome da variável, constante ou registrador temporário contendo o resultado da expressão."""
        if isinstance(node, IntLiteralNode):
            return str(node.value)

        elif isinstance(node, BoolLiteralNode):
            return "1" if node.value else "0"

        elif isinstance(node, StringLiteralNode):
            return f'"{node.value}"'

        elif isinstance(node, VarNode):
            return node.name

        elif isinstance(node, UnaryOpNode):
            operand_val = self._visit_expr(node.operand)
            temp = self._new_temp()
            self.instructions.append(f"{temp} = {node.op} {operand_val}")
            return temp

        elif isinstance(node, BinaryOpNode):
            left_val = self._visit_expr(node.left)
            right_val = self._visit_expr(node.right)
            temp = self._new_temp()
            self.instructions.append(f"{temp} = {left_val} {node.op} {right_val}")
            return temp

        return "0"

    def format_tac(self):
        return "\n".join(self.instructions)
