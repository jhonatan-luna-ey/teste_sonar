import os
import sys

def exemplo_funcao(var1: int, var2: int) -> int:
    if not isinstance(var1, int) or not isinstance(var2, int):
        raise TypeError("Both arguments must be integers")
    resultado = var1 + var2
    return resultado

def calculo_inadequado(local_var):
    resultado = 0
    for i in range(10):
        resultado = i + local_var
    print(resultado)

def leitura_arquivo():
    if not os.path.exists('arquivo_inexistente.txt'):
        print("File does not exist")
        return
    # Abertura de arquivo com gerenciamento de contexto
    with open('arquivo_inexistente.txt', 'r') as arquivo:
        linhas = arquivo.readlines()
        print(linhas)

def main():
    try:
        exemplo_funcao(5, 10)  # Erro de tipo corrigido para números inteiros
    except TypeError as e:
        print(e)
    calculo_inadequado(10)
    leitura_arquivo()

if __name__ == "__main__":
    main()