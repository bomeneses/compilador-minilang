# ==================================================
# NÓS DA ÁRVORE DE SINTAXE ABSTRATA (AST)
# ==================================================

class ASTNode:
    def __repr__(self):
        return self.__class__.__name__


def format_ast(node, indent="", is_last=True):
    """Retorna uma representação gráfica em árvore de texto formatada da AST."""
    if node is None:
        return ""

    prefix = "└── " if is_last else "├── "
    child_indent = indent + ("    " if is_last else "│   ")

    lines = []
    
    if isinstance(node, ProgramNode):
        lines.append(f"{indent}{prefix}Programa: {node.name}")
        total = len(node.var_decls) + (1 if node.body else 0)
        idx = 0
        for decl in node.var_decls:
            idx += 1
            lines.append(format_ast(decl, child_indent, idx == total))
        if node.body:
            idx += 1
            lines.append(format_ast(node.body, child_indent, idx == total))

    elif isinstance(node, VarDeclNode):
        vars_str = ", ".join(node.vars)
        lines.append(f"{indent}{prefix}DeclaracaoVar ({node.var_type}): {vars_str}")

    elif isinstance(node, BlockNode):
        lines.append(f"{indent}{prefix}Bloco")
        for i, stmt in enumerate(node.statements):
            lines.append(format_ast(stmt, child_indent, i == len(node.statements) - 1))

    elif isinstance(node, AssignNode):
        lines.append(f"{indent}{prefix}Atribuicao: {node.var_name} =")
        lines.append(format_ast(node.expr, child_indent, True))

    elif isinstance(node, IfNode):
        lines.append(f"{indent}{prefix}Se")
        has_else = node.else_branch is not None
        lines.append(format_ast(node.condition, child_indent, False))
        lines.append(format_ast(node.then_branch, child_indent, not has_else))
        if has_else:
            lines.append(format_ast(node.else_branch, child_indent, True))

    elif isinstance(node, WhileNode):
        lines.append(f"{indent}{prefix}Enquanto")
        lines.append(format_ast(node.condition, child_indent, False))
        lines.append(format_ast(node.body, child_indent, True))

    elif isinstance(node, ReadNode):
        lines.append(f"{indent}{prefix}Leia ({node.var_name})")

    elif isinstance(node, WriteNode):
        lines.append(f"{indent}{prefix}Escreva")
        lines.append(format_ast(node.expr, child_indent, True))

    elif isinstance(node, BinaryOpNode):
        lines.append(f"{indent}{prefix}OpBinaria ('{node.op}')")
        lines.append(format_ast(node.left, child_indent, False))
        lines.append(format_ast(node.right, child_indent, True))

    elif isinstance(node, UnaryOpNode):
        lines.append(f"{indent}{prefix}OpUnaria ('{node.op}')")
        lines.append(format_ast(node.operand, child_indent, True))

    elif isinstance(node, VarNode):
        lines.append(f"{indent}{prefix}Var ({node.name})")

    elif isinstance(node, IntLiteralNode):
        lines.append(f"{indent}{prefix}LiteralInteiro ({node.value})")

    elif isinstance(node, BoolLiteralNode):
        lines.append(f"{indent}{prefix}LiteralBooleano ({node.value})")

    elif isinstance(node, StringLiteralNode):
        lines.append(f'{indent}{prefix}LiteralCadeia ("{node.value}")')

    return "\n".join(lines)


class ProgramNode(ASTNode):
    def __init__(self, name, var_decls, body, line=1, col=1):
        self.name = name
        self.var_decls = var_decls
        self.body = body
        self.line = line
        self.col = col

class VarDeclNode(ASTNode):
    def __init__(self, vars_list, var_type, line, col):
        self.vars = vars_list
        self.var_type = var_type
        self.line = line
        self.col = col

class BlockNode(ASTNode):
    def __init__(self, statements, line, col):
        self.statements = statements
        self.line = line
        self.col = col

class AssignNode(ASTNode):
    def __init__(self, var_name, expr, line, col):
        self.var_name = var_name
        self.expr = expr
        self.line = line
        self.col = col

class IfNode(ASTNode):
    def __init__(self, condition, then_branch, else_branch=None, line=1, col=1):
        self.condition = condition
        self.then_branch = then_branch
        self.else_branch = else_branch
        self.line = line
        self.col = col

class WhileNode(ASTNode):
    def __init__(self, condition, body, line, col):
        self.condition = condition
        self.body = body
        self.line = line
        self.col = col

class ReadNode(ASTNode):
    def __init__(self, var_name, line, col):
        self.var_name = var_name
        self.line = line
        self.col = col

class WriteNode(ASTNode):
    def __init__(self, expr, line, col):
        self.expr = expr
        self.line = line
        self.col = col

class BinaryOpNode(ASTNode):
    def __init__(self, left, op, right, line, col):
        self.left = left
        self.op = op
        self.right = right
        self.line = line
        self.col = col

class UnaryOpNode(ASTNode):
    def __init__(self, op, operand, line, col):
        self.op = op
        self.operand = operand
        self.line = line
        self.col = col

class VarNode(ASTNode):
    def __init__(self, name, line, col):
        self.name = name
        self.line = line
        self.col = col

class IntLiteralNode(ASTNode):
    def __init__(self, value, line, col):
        self.value = value
        self.line = line
        self.col = col

class BoolLiteralNode(ASTNode):
    def __init__(self, value, line, col):
        self.value = value
        self.line = line
        self.col = col

class StringLiteralNode(ASTNode):
    def __init__(self, value, line, col):
        self.value = value
        self.line = line
        self.col = col
