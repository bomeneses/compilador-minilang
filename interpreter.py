# ==================================================
# MÓDULO 6: INTERPRETADOR DIRETO DA AST
# ==================================================

from ast_nodes import (
    ProgramNode, VarDeclNode, BlockNode, AssignNode, IfNode, WhileNode,
    ReadNode, WriteNode, BinaryOpNode, UnaryOpNode, VarNode,
    IntLiteralNode, BoolLiteralNode, StringLiteralNode
)


class InterpreterRuntimeError(Exception):
    def __init__(self, message, line=1, col=1):
        self.message = message
        self.line = line
        self.col = col
        super().__init__(f"[Erro de Execução] Linha {line}, Coluna {col}: {message}")


class Interpreter:
    """
    Interpretador direto da AST para a linguagem MiniLang.
    Executa os comandos do programa e gerencia a memória de variáveis em tempo de execução.
    """
    def __init__(self, input_func=None, output_func=None):
        self.env = {}
        self.input_func = input_func or self._default_input
        self.output_func = output_func or self._default_output

    def _default_input(self, prompt=""):
        try:
            val = input(prompt)
            return val
        except EOFError:
            return ""

    def _default_output(self, val):
        print(f"[SAÍDA MINILANG]: {val}")

    def execute(self, node):
        self.env = {}
        self._visit(node)

    def _visit(self, node):
        if node is None:
            return None

        if isinstance(node, ProgramNode):
            # Inicializa variáveis com valores padrão (0 para inteiro, False para booleano, "" para cadeia)
            for decl in node.var_decls:
                if decl.var_type == "inteiro":
                    default_val = 0
                elif decl.var_type == "booleano":
                    default_val = False
                elif decl.var_type == "cadeia":
                    default_val = ""
                else:
                    default_val = None

                for var_name in decl.vars:
                    self.env[var_name] = default_val

            if node.body:
                self._visit(node.body)
            return None

        elif isinstance(node, BlockNode):
            for stmt in node.statements:
                self._visit(stmt)
            return None

        elif isinstance(node, AssignNode):
            val = self._eval_expr(node.expr)
            self.env[node.var_name] = val
            return None

        elif isinstance(node, ReadNode):
            raw_val = self.input_func(f"Informe valor para '{node.var_name}': ")
            current_val = self.env.get(node.var_name, 0)
            if isinstance(current_val, bool):
                self.env[node.var_name] = raw_val.strip().lower() in ("verdadeiro", "true", "1")
            elif isinstance(current_val, str):
                self.env[node.var_name] = str(raw_val)
            else:
                try:
                    self.env[node.var_name] = int(raw_val)
                except ValueError:
                    raise InterpreterRuntimeError(
                        f"Entrada inválida '{raw_val}' para variável inteira '{node.var_name}'.",
                        node.line, node.col
                    )
            return None

        elif isinstance(node, WriteNode):
            val = self._eval_expr(node.expr)
            if isinstance(val, bool):
                disp_val = "verdadeiro" if val else "falso"
            else:
                disp_val = str(val)
            self.output_func(disp_val)
            return None

        elif isinstance(node, IfNode):
            cond = self._eval_expr(node.condition)
            if cond is True:
                self._visit(node.then_branch)
            elif node.else_branch:
                self._visit(node.else_branch)
            return None

        elif isinstance(node, WhileNode):
            while self._eval_expr(node.condition) is True:
                self._visit(node.body)
            return None

        elif isinstance(node, VarDeclNode):
            return None

        return None

    def _eval_expr(self, node):
        if isinstance(node, IntLiteralNode):
            return node.value

        elif isinstance(node, BoolLiteralNode):
            return node.value

        elif isinstance(node, StringLiteralNode):
            return node.value

        elif isinstance(node, VarNode):
            if node.name not in self.env:
                raise InterpreterRuntimeError(f"Variável '{node.name}' não inicializada.", node.line, node.col)
            return self.env[node.name]

        elif isinstance(node, UnaryOpNode):
            val = self._eval_expr(node.operand)
            if node.op == '-':
                return -val
            elif node.op in ('não', '!'):
                return not val

        elif isinstance(node, BinaryOpNode):
            left = self._eval_expr(node.left)
            right = self._eval_expr(node.right)
            op = node.op

            if op == '+':
                if isinstance(left, str) or isinstance(right, str):
                    return str(left) + str(right)
                return left + right
            elif op == '-':
                return left - right
            elif op == '*':
                return left * right
            elif op == '/':
                if right == 0:
                    raise InterpreterRuntimeError("Divisão por zero em tempo de execução.", node.line, node.col)
                return left // right
            elif op == '%':
                if right == 0:
                    raise InterpreterRuntimeError("Módulo por zero em tempo de execução.", node.line, node.col)
                return left % right
            elif op == '==':
                return left == right
            elif op == '!=':
                return left != right
            elif op == '<':
                return left < right
            elif op == '<=':
                return left <= right
            elif op == '>':
                return left > right
            elif op == '>=':
                return left >= right
            elif op == 'e':
                return bool(left and right)
            elif op == 'ou':
                return bool(left or right)

        return 0
