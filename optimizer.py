# ==================================================
# MÓDULO 4: OTIMIZADOR DE AST
# ==================================================

from ast_nodes import (
    ProgramNode, VarDeclNode, BlockNode, AssignNode, IfNode, WhileNode,
    ReadNode, WriteNode, BinaryOpNode, UnaryOpNode, VarNode,
    IntLiteralNode, BoolLiteralNode, StringLiteralNode
)


class ASTOptimizer:
    """
    Otimizador de AST para MiniLang.
    Aplica técnicas de:
    - Constant Folding (Dobramento de Constantes para inteiros, booleanos e cadeias)
    - Simplificações Algébricas (ex: x + 0 -> x, x * 0 -> 0)
    - Eliminação de Código Morto em condicionais estáticas (ex: se (falso) { ... })
    """
    def __init__(self):
        self.optimizations_count = 0

    def optimize(self, node):
        if node is None:
            return None

        if isinstance(node, ProgramNode):
            node.body = self.optimize(node.body)
            return node

        elif isinstance(node, BlockNode):
            new_stmts = []
            for stmt in node.statements:
                opt_stmt = self.optimize(stmt)
                if opt_stmt is not None:
                    new_stmts.append(opt_stmt)
            node.statements = new_stmts
            return node

        elif isinstance(node, AssignNode):
            node.expr = self.optimize(node.expr)
            return node

        elif isinstance(node, WriteNode):
            node.expr = self.optimize(node.expr)
            return node

        elif isinstance(node, ReadNode):
            return node

        elif isinstance(node, VarDeclNode):
            return node

        elif isinstance(node, IfNode):
            node.condition = self.optimize(node.condition)
            node.then_branch = self.optimize(node.then_branch)
            if node.else_branch:
                node.else_branch = self.optimize(node.else_branch)

            # Eliminação de código morto se a condição for uma constante booleana
            if isinstance(node.condition, BoolLiteralNode):
                self.optimizations_count += 1
                if node.condition.value is True:
                    return node.then_branch
                else:
                    return node.else_branch  # pode ser None se não houver senão
            return node

        elif isinstance(node, WhileNode):
            node.condition = self.optimize(node.condition)
            node.body = self.optimize(node.body)

            # Se a condição for estaticamente falsa, o laço nunca executa
            if isinstance(node.condition, BoolLiteralNode) and node.condition.value is False:
                self.optimizations_count += 1
                return None
            return node

        elif isinstance(node, UnaryOpNode):
            node.operand = self.optimize(node.operand)

            # Constant Folding unário
            if node.op == '-' and isinstance(node.operand, IntLiteralNode):
                self.optimizations_count += 1
                return IntLiteralNode(-node.operand.value, node.line, node.col)

            if node.op in ('não', '!') and isinstance(node.operand, BoolLiteralNode):
                self.optimizations_count += 1
                return BoolLiteralNode(not node.operand.value, node.line, node.col)

            return node

        elif isinstance(node, BinaryOpNode):
            left = self.optimize(node.left)
            right = self.optimize(node.right)
            node.left = left
            node.right = right

            op = node.op

            # 1. Constant Folding para Cadeias (String Concatenation)
            if op == '+':
                if isinstance(left, StringLiteralNode) and isinstance(right, StringLiteralNode):
                    self.optimizations_count += 1
                    return StringLiteralNode(left.value + right.value, node.line, node.col)

                if isinstance(left, StringLiteralNode) and isinstance(right, IntLiteralNode):
                    self.optimizations_count += 1
                    return StringLiteralNode(left.value + str(right.value), node.line, node.col)

                if isinstance(left, IntLiteralNode) and isinstance(right, StringLiteralNode):
                    self.optimizations_count += 1
                    return StringLiteralNode(str(left.value) + right.value, node.line, node.col)

            # 2. Constant Folding com dois inteiros
            if isinstance(left, IntLiteralNode) and isinstance(right, IntLiteralNode):
                self.optimizations_count += 1
                v1, v2 = left.value, right.value
                if op == '+':
                    return IntLiteralNode(v1 + v2, node.line, node.col)
                elif op == '-':
                    return IntLiteralNode(v1 - v2, node.line, node.col)
                elif op == '*':
                    return IntLiteralNode(v1 * v2, node.line, node.col)
                elif op == '/' and v2 != 0:
                    return IntLiteralNode(v1 // v2, node.line, node.col)
                elif op == '%' and v2 != 0:
                    return IntLiteralNode(v1 % v2, node.line, node.col)
                elif op == '==':
                    return BoolLiteralNode(v1 == v2, node.line, node.col)
                elif op == '!=':
                    return BoolLiteralNode(v1 != v2, node.line, node.col)
                elif op == '<':
                    return BoolLiteralNode(v1 < v2, node.line, node.col)
                elif op == '<=':
                    return BoolLiteralNode(v1 <= v2, node.line, node.col)
                elif op == '>':
                    return BoolLiteralNode(v1 > v2, node.line, node.col)
                elif op == '>=':
                    return BoolLiteralNode(v1 >= v2, node.line, node.col)

            # 3. Constant Folding com dois booleanos
            if isinstance(left, BoolLiteralNode) and isinstance(right, BoolLiteralNode):
                self.optimizations_count += 1
                b1, b2 = left.value, right.value
                if op == 'e':
                    return BoolLiteralNode(b1 and b2, node.line, node.col)
                elif op == 'ou':
                    return BoolLiteralNode(b1 or b2, node.line, node.col)
                elif op == '==':
                    return BoolLiteralNode(b1 == b2, node.line, node.col)
                elif op == '!=':
                    return BoolLiteralNode(b1 != b2, node.line, node.col)

            # 4. Simplificações Algébricas (Inteiros)
            if op == '+':
                if isinstance(right, IntLiteralNode) and right.value == 0:
                    self.optimizations_count += 1
                    return left
                if isinstance(left, IntLiteralNode) and left.value == 0:
                    self.optimizations_count += 1
                    return right

            elif op == '*':
                if isinstance(right, IntLiteralNode):
                    if right.value == 1:
                        self.optimizations_count += 1
                        return left
                    if right.value == 0:
                        self.optimizations_count += 1
                        return IntLiteralNode(0, node.line, node.col)
                if isinstance(left, IntLiteralNode):
                    if left.value == 1:
                        self.optimizations_count += 1
                        return right
                    if left.value == 0:
                        self.optimizations_count += 1
                        return IntLiteralNode(0, node.line, node.col)

            # 5. Simplificações Lógicas
            elif op == 'e':
                if isinstance(left, BoolLiteralNode):
                    if left.value is True:
                        self.optimizations_count += 1
                        return right
                    if left.value is False:
                        self.optimizations_count += 1
                        return BoolLiteralNode(False, node.line, node.col)
                if isinstance(right, BoolLiteralNode):
                    if right.value is True:
                        self.optimizations_count += 1
                        return left
                    if right.value is False:
                        self.optimizations_count += 1
                        return BoolLiteralNode(False, node.line, node.col)

            elif op == 'ou':
                if isinstance(left, BoolLiteralNode):
                    if left.value is True:
                        self.optimizations_count += 1
                        return BoolLiteralNode(True, node.line, node.col)
                    if left.value is False:
                        self.optimizations_count += 1
                        return right
                if isinstance(right, BoolLiteralNode):
                    if right.value is True:
                        self.optimizations_count += 1
                        return BoolLiteralNode(True, node.line, node.col)
                    if right.value is False:
                        self.optimizations_count += 1
                        return left

            return node

        return node
