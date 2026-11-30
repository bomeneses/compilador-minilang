# ==================================================
# PROGRAMA DE DEMONSTRAÇÃO MINILANG
# Código de teste para compilação e execução
# ==================================================

programa demonstracaoMiniLang;

var autor, mensagem, status: cadeia;
var x, contador, acumulador: inteiro;
var ativo: booleano;

{
    autor = "Lucas";
    mensagem = "Compilador MiniLang - Demonstração";
    
    escreva("========================================");
    escreva(mensagem);
    escreva("Autor: " + autor);
    escreva("========================================");

    # Teste de Expressões Aritméticas e Otimização (Constant Folding)
    acumulador = 10 + 5 * 2;
    escreva("Resultado da expressão (10 + 5 * 2):");
    escreva(acumulador);

    # Teste de Estruturas Condicionais (se / senão) e Operadores Lógicos
    x = 15;
    ativo = verdadeiro;

    se (x > 10 e ativo) {
        status = "Status: Condição Verdadeira (x > 10 e ativo)";
        escreva(status);
    } senão {
        status = "Status: Condição Falsa";
        escreva(status);
    }

    # Teste de Laço de Repetição (enquanto)
    escreva("Iniciando contagem no laço 'enquanto':");
    contador = 1;
    enquanto (contador <= 3) {
        escreva("Passo da contagem:");
        escreva(contador);
        contador = contador + 1;
    }

    escreva("========================================");
    escreva("Demonstração finalizada com sucesso!");
    escreva("========================================");
}
.
