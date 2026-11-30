# ==================================================
# MÓDULO 2: ANALISADOR SINTÁTICO (PARSER)
# ==================================================

from lexer import (
    TOKEN_KEYWORD, TOKEN_ID, TOKEN_INT, TOKEN_BOOL, TOKEN_STRING,
    TOKEN_OP, TOKEN_DELIM, TOKEN_EOF
)
from ast_nodes import (
    ProgramNode, VarDeclNode, BlockNode, AssignNode,
    IfNode, WhileNode, ReadNode, WriteNode, BinaryOpNode,
    UnaryOpNode, VarNode, IntLiteralNode, BoolLiteralNode, StringLiteralNode
)


class ParserError(Exception):
    def __init__(self, message, line, column):
        self.message = message
        self.line = line
        self.column = column
        super().__init__(f"[Erro Sintático] Linha {line}, Coluna {column}: {message}")


class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.pos = 0
        self.current_token = self.tokens[self.pos] if tokens else None

    def _peek(self):
        return self.current_token

    def _advance(self):
        token = self.current_token
        self.pos += 1
        if self.pos < len(self.tokens):
            self.current_token = self.tokens[self.pos]
        else:
            self.current_token = self.tokens[-1]  # Manter EOF
        return token

    def _match(self, expected_type, expected_value=None):
        """Verifica e consome o token atual se corresponder ao esperado."""
        token = self._peek()

        if token.type == expected_type:
            if expected_value is None or token.value == expected_value:
                return self._advance()

        val_str = f" '{expected_value}'" if expected_value else ""
        raise ParserError(
            f"Esperado token {expected_type}{val_str}, mas encontrado '{token.value}' ({token.type}).",
            token.line, token.column
        )

    def parse(self):
        """Ponto de entrada: programa <id> ; <declaracoes> <bloco> ."""
        start_token = self._peek()
        self._match(TOKEN_KEYWORD, "programa")
        
        prog_id_token = self._match(TOKEN_ID)
        prog_name = prog_id_token.value
        
        self._match(TOKEN_DELIM, ";")

        # Processar declarações de variáveis (var x, y: inteiro;)
        var_decls = []
        while self._peek().type == TOKEN_KEYWORD and self._peek().value == "var":
            var_decls.append(self._parse_var_decl())

        # Processar bloco principal de código
        body = self._parse_block()

        # Programa deve encerrar com ponto final '.'
        self._match(TOKEN_DELIM, ".")
        self._match(TOKEN_EOF)

        return ProgramNode(prog_name, var_decls, body, start_token.line, start_token.column)

    def _parse_var_decl(self):
        """var <id_list> : <tipo> ;"""
        start_token = self._match(TOKEN_KEYWORD, "var")
        
        var_names = [self._match(TOKEN_ID).value]
        while self._peek().type == TOKEN_DELIM and self._peek().value == ",":
            self._advance()
            var_names.append(self._match(TOKEN_ID).value)

        self._match(TOKEN_DELIM, ":")

        type_token = self._peek()
        if type_token.type == TOKEN_KEYWORD and type_token.value in ("inteiro", "booleano", "cadeia"):
            self._advance()
            var_type = type_token.value
        else:
            raise ParserError(
                f"Tipo inválido '{type_token.value}'. Esperado 'inteiro', 'booleano' ou 'cadeia'.",
                type_token.line, type_token.column
            )

        self._match(TOKEN_DELIM, ";")
        return VarDeclNode(var_names, var_type, start_token.line, start_token.column)

    def _parse_block(self):
        """{ <comandos> }"""
        start_token = self._match(TOKEN_DELIM, "{")
        statements = []

        while not (self._peek().type == TOKEN_DELIM and self._peek().value == "}"):
            if self._peek().type == TOKEN_EOF:
                raise ParserError("Bloco não fechado. Esperado '}' antes do fim do arquivo.", self._peek().line, self._peek().column)
            statements.append(self._parse_statement())

        self._match(TOKEN_DELIM, "}")
        return BlockNode(statements, start_token.line, start_token.column)

    def _parse_statement(self):
        """Analisa um comando (se, enquanto, leia, escreva, atribuição ou bloco aninhado)."""
        token = self._peek()

        if token.type == TOKEN_DELIM and token.value == "{":
            return self._parse_block()

        if token.type == TOKEN_KEYWORD and token.value == "se":
            return self._parse_if()

        if token.type == TOKEN_KEYWORD and token.value == "enquanto":
            return self._parse_while()

        if token.type == TOKEN_KEYWORD and token.value == "leia":
            return self._parse_read()

        if token.type == TOKEN_KEYWORD and token.value == "escreva":
            return self._parse_write()

        if token.type == TOKEN_ID:
            return self._parse_assign()

        raise ParserError(f"Comando ou estrutura inválida iniciando com '{token.value}'.", token.line, token.column)

    def _parse_if(self):
        """se ( <expressao> ) <comando> [ senão <comando> ]"""
        start_token = self._match(TOKEN_KEYWORD, "se")
        self._match(TOKEN_DELIM, "(")
        condition = self._parse_expr()
        self._match(TOKEN_DELIM, ")")

        then_branch = self._parse_statement_or_block()

        # Resolução do Dangling Else: Associa 'senão' ao 'se' mais próximo
        else_branch = None
        if self._peek().type == TOKEN_KEYWORD and self._peek().value == "senão":
            self._advance()
            else_branch = self._parse_statement_or_block()

        return IfNode(condition, then_branch, else_branch, start_token.line, start_token.column)

    def _parse_while(self):
        """enquanto ( <expressao> ) <comando>"""
        start_token = self._match(TOKEN_KEYWORD, "enquanto")
        self._match(TOKEN_DELIM, "(")
        condition = self._parse_expr()
        self._match(TOKEN_DELIM, ")")

        body = self._parse_statement_or_block()
        return WhileNode(condition, body, start_token.line, start_token.column)

    def _parse_statement_or_block(self):
        if self._peek().type == TOKEN_DELIM and self._peek().value == "{":
            return self._parse_block()
        return self._parse_statement()

    def _parse_read(self):
        """leia ( <id> ) ;"""
        start_token = self._match(TOKEN_KEYWORD, "leia")
        self._match(TOKEN_DELIM, "(")
        var_token = self._match(TOKEN_ID)
        self._match(TOKEN_DELIM, ")")
        self._match(TOKEN_DELIM, ";")
        return ReadNode(var_token.value, start_token.line, start_token.column)

    def _parse_write(self):
        """escreva ( <expressao> ) ;"""
        start_token = self._match(TOKEN_KEYWORD, "escreva")
        self._match(TOKEN_DELIM, "(")
        expr = self._parse_expr()
        self._match(TOKEN_DELIM, ")")
        self._match(TOKEN_DELIM, ";")
        return WriteNode(expr, start_token.line, start_token.column)

    def _parse_assign(self):
        """<id> = <expressao> ;"""
        var_token = self._match(TOKEN_ID)
        self._match(TOKEN_OP, "=")
        expr = self._parse_expr()
        self._match(TOKEN_DELIM, ";")
        return AssignNode(var_token.value, expr, var_token.line, var_token.column)

    # --- ANÁLISE DE EXPRESSÕES COM PRECEDÊNCIA ---

    def _parse_expr(self):
        """Nível 1: Operador Lógico 'ou'"""
        node = self._parse_and_expr()

        while self._peek().type == TOKEN_KEYWORD and self._peek().value == "ou":
            op_token = self._advance()
            right = self._parse_and_expr()
            node = BinaryOpNode(node, op_token.value, right, op_token.line, op_token.column)

        return node

    def _parse_and_expr(self):
        """Nível 2: Operador Lógico 'e'"""
        node = self._parse_relational_expr()

        while self._peek().type == TOKEN_KEYWORD and self._peek().value == "e":
            op_token = self._advance()
            right = self._parse_relational_expr()
            node = BinaryOpNode(node, op_token.value, right, op_token.line, op_token.column)

        return node

    def _parse_relational_expr(self):
        """Nível 3: Operadores Relacionais (==, !=, <, <=, >, >=)"""
        node = self._parse_additive_expr()

        relational_ops = ("==", "!=", "<", "<=", ">", ">=")
        while self._peek().type == TOKEN_OP and self._peek().value in relational_ops:
            op_token = self._advance()
            right = self._parse_additive_expr()
            node = BinaryOpNode(node, op_token.value, right, op_token.line, op_token.column)

        return node

    def _parse_additive_expr(self):
        """Nível 4: Adição e Subtração (+, -) e Concatenação"""
        node = self._parse_multiplicative_expr()

        while self._peek().type == TOKEN_OP and self._peek().value in ("+", "-"):
            op_token = self._advance()
            right = self._parse_multiplicative_expr()
            node = BinaryOpNode(node, op_token.value, right, op_token.line, op_token.column)

        return node

    def _parse_multiplicative_expr(self):
        """Nível 5: Multiplicação, Divisão e Módulo (*, /, %)"""
        node = self._parse_unary_expr()

        while self._peek().type == TOKEN_OP and self._peek().value in ("*", "/", "%"):
            op_token = self._advance()
            right = self._parse_unary_expr()
            node = BinaryOpNode(node, op_token.value, right, op_token.line, op_token.column)

        return node

    def _parse_unary_expr(self):
        """Nível 6: Operadores Unários ('não', '-')"""
        token = self._peek()

        if (token.type == TOKEN_KEYWORD and token.value == "não") or \
           (token.type == TOKEN_OP and token.value == "-"):
            op_token = self._advance()
            operand = self._parse_unary_expr()
            return UnaryOpNode(op_token.value, operand, op_token.line, op_token.column)

        return self._parse_primary_expr()

    def _parse_primary_expr(self):
        """Nível 7: Fatores Primários (Variável, Literais Inteiros, Booleanos, Cadeias e Expressões entre Parênteses)"""
        token = self._peek()

        if token.type == TOKEN_INT:
            self._advance()
            return IntLiteralNode(token.value, token.line, token.column)

        if token.type == TOKEN_BOOL:
            self._advance()
            bool_val = (token.value == "verdadeiro")
            return BoolLiteralNode(bool_val, token.line, token.column)

        if token.type == TOKEN_STRING:
            self._advance()
            return StringLiteralNode(token.value, token.line, token.column)

        if token.type == TOKEN_ID:
            self._advance()
            return VarNode(token.value, token.line, token.column)

        if token.type == TOKEN_DELIM and token.value == "(":
            self._advance()
            expr = self._parse_expr()
            self._match(TOKEN_DELIM, ")")
            return expr

        raise ParserError(f"Expressão inválida iniciando com '{token.value}'.", token.line, token.column)
