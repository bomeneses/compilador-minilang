# ==================================================
# MÓDULO 3A: TABELA DE SÍMBOLOS COM ESCOPOS ANINHADOS
# ==================================================

class Symbol:
    def __init__(self, name, var_type, scope_level, line, col):
        self.name = name
        self.var_type = var_type  # "inteiro", "booleano" ou "cadeia"
        self.scope_level = scope_level
        self.line = line
        self.col = col
        self.is_initialized = False

    def __repr__(self):
        return f"Symbol(nome='{self.name}', tipo='{self.var_type}', escopo={self.scope_level}, pos=L{self.line}:C{self.col})"


class SymbolTable:
    def __init__(self):
        # Pilha de escopos (dicionários) da raiz aos escopos mais internos
        self.scopes = [{}]
        self.scope_level = 0
        # Registro completo de todos os símbolos declarados
        self.all_symbols = []

    def enter_scope(self):
        """Abre um novo escopo aninhado."""
        self.scope_level += 1
        self.scopes.append({})

    def exit_scope(self):
        """Fecha o escopo atual (desempilha)."""
        if len(self.scopes) > 1:
            self.scopes.pop()
            self.scope_level -= 1

    def define(self, name, var_type, line, col):
        """Define uma variável no escopo atual. Retorna True se criada, False se redeclarada no mesmo escopo."""
        current_scope = self.scopes[-1]
        if name in current_scope:
            return False  # Erro de redeclaração no mesmo escopo
        
        sym = Symbol(name, var_type, self.scope_level, line, col)
        current_scope[name] = sym
        self.all_symbols.append(sym)
        return True

    def lookup(self, name):
        """Busca uma variável do escopo mais interno ao mais externo (global)."""
        for scope in reversed(self.scopes):
            if name in scope:
                return scope[name]
        return None

    def format_table(self):
        """Gera uma exibição formatada da Tabela de Símbolos."""
        if not self.all_symbols:
            return "Tabela de Símbolos vazia."

        header = f"{'Nome':<15} | {'Tipo':<10} | {'Escopo':<8} | {'Posição':<10}"
        divider = "-" * len(header)
        lines = [header, divider]

        for sym in self.all_symbols:
            pos_str = f"L{sym.line}:C{sym.col}"
            lines.append(f"{sym.name:<15} | {sym.var_type:<10} | {sym.scope_level:<8} | {pos_str:<10}")

        return "\n".join(lines)
