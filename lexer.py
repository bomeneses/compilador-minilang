import sys

# Categorias de Tokens
TOKEN_KEYWORD = "PALAVRA_RESERVADA"
TOKEN_ID      = "IDENTIFICADOR"
TOKEN_INT     = "LITERAL_INTEIRO"
TOKEN_BOOL    = "LITERAL_BOOLEANO"
TOKEN_OP      = "OPERADOR"
TOKEN_DELIM   = "DELIMITADOR"
TOKEN_EOF     = "FIM_DE_ARQUIVO"

# Palavras Reservadas da MiniLang
KEYWORDS = {
    "programa", "var", "inteiro", "booleano", "se", "senão",
    "enquanto", "escreva", "leia", "verdadeiro", "falso",
    "e", "ou", "não", "fim"
}

class Token:
    def __init__(self, type_, value, line, column):
        self.type = type_
        self.value = value
        self.line = line
        self.column = column

    def __repr__(self):
        return f"Token({self.type}, '{self.value}', Linha:{self.line}, Col:{self.column})"


class LexerError(Exception):
    def __init__(self, message, line, column):
        self.message = message
        self.line = line
        self.column = column
        super().__init__(f"[Erro Léxico] Linha {line}, Coluna {column}: {message}")


class Lexer:
    def __init__(self, source_code):
        self.code = source_code
        self.pos = 0
        self.line = 1
        self.column = 1
        self.length = len(source_code)

    def _peek(self):
        """Retorna o caractere atual sem avançar o ponteiro."""
        if self.pos < self.length:
            return self.code[self.pos]
        return None

    def _advance(self):
        """Avança o ponteiro e atualiza linha e coluna."""
        ch = self._peek()
        if ch is not None:
            self.pos += 1
            if ch == '\n':
                self.line += 1
                self.column = 1
            else:
                self.column += 1
        return ch

    def tokenize(self):
        """Varre todo o texto e retorna a lista de tokens."""
        tokens = []

        while self.pos < self.length:
            ch = self._peek()

            # 1. Ignorar espaços em branco e quebras de linha
            if ch.isspace():
                self._advance()
                continue

            # 2. Ignorar Comentários (# até o fim da linha)
            if ch == '#':
                while self._peek() is not None and self._peek() != '\n':
                    self._advance()
                continue

            start_line = self.line
            start_col = self.column

            # 3. Delimitadores
            if ch in '(){};:,.':
                val = self._advance()
                tokens.append(Token(TOKEN_DELIM, val, start_line, start_col))
                continue

            # 4. Operadores com Lookahead (=, ==, <, <=, >, >=, !=)
            if ch in '=<>!+-*/%':
                val = self._advance()
                next_ch = self._peek()

                # Lookahead para operadores compostos
                if val == '=' and next_ch == '=':
                    val += self._advance()
                elif val == '<' and next_ch == '=':
                    val += self._advance()
                elif val == '>' and next_ch == '=':
                    val += self._advance()
                elif val == '!' and next_ch == '=':
                    val += self._advance()
                elif val == '!':
                    # '!' sozinho não é um operador válido na MiniLang
                    raise LexerError(f"Caractere inválido '{val}'. Esperado '!='.", start_line, start_col)

                tokens.append(Token(TOKEN_OP, val, start_line, start_col))
                continue

            # 5. Identificadores e Palavras Reservadas
            if ch.isalpha() or ch == '_':
                val = ""
                while self._peek() is not None and (self._peek().isalnum() or self._peek() == '_'):
                    val += self._advance()

                if val in KEYWORDS:
                    if val in ("verdadeiro", "falso"):
                        tokens.append(Token(TOKEN_BOOL, val, start_line, start_col))
                    else:
                        tokens.append(Token(TOKEN_KEYWORD, val, start_line, start_col))
                else:
                    tokens.append(Token(TOKEN_ID, val, start_line, start_col))
                continue

            # 6. Números Inteiros
            if ch.isdigit():
                val = ""
                while self._peek() is not None and self._peek().isdigit():
                    val += self._advance()
                tokens.append(Token(TOKEN_INT, int(val), start_line, start_col))
                continue

            # 7. Caractere não reconhecido -> Erro Léxico
            invalid_char = self._advance()
            raise LexerError(f"Caractere não reconhecido '{invalid_char}'", start_line, start_col)

        tokens.append(Token(TOKEN_EOF, "EOF", self.line, self.column))
        return tokens
