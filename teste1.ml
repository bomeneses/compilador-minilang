# Programa de teste completo da MiniLang
programa testeCompleto;
var x, contador, soma: inteiro;
var ativo: booleano;
{
    # Exemplo com Constant Folding (20 + 10 * 2 -> otimizado para 40)
    soma = 20 + 10 * 2;
    escreva(soma);

    x = 5;
    contador = 1;
    
    # Laço enquanto para somar valores de 1 até 5
    enquanto (contador <= x) {
        escreva(contador);
        contador = contador + 1;
    }

    ativo = verdadeiro;
    se (ativo e (x == 5)) {
        escreva(999);
    } senão {
        escreva(0);
    }
}
.
