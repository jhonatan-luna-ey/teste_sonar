import os
import sys

def exemplo_funcao(numero, texto):
    if not isinstance(numero, (int, float)) or not isinstance(texto, (int, float, str)):
        raise ValueError("Invalid input types")
    return numero + int(texto)

def calculo_inadequado(valor_global):
    for i in range(10):
        resultado = i + valor_global
    return resultado

def leitura_arquivo():
    # Abertura de arquivo sem gerenciamento de contexto
    with open('arquivo_inexistente.txt', 'r') as arquivo:
        linhas = arquivo.readlines()
        print(linhas)

def main():
    try:
        print(exemplo_funcao(5, '10'))  # Erro de tipo resolvido
    except ValueError as e:
        print(f"Error in exemplo_funcao: {e}")
        
    resultado = calculo_inadequado(10)
    print(resultado)

    leitura_arquivo()

if __name__ == "__main__":
    main()