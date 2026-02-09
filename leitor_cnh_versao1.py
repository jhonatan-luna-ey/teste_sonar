import easyocr
import numpy
import os
import cv2

path_image = "C://Users//NZ366ES//OneDrive - EY//Documents//Projeto Interno - Ciencia de Dados//EasyOCR//pictures//cnh"

"""
Pelos testes realizados, o EasyOCR le as imagens de cima pra baixo e de esquerda para direita


O resultado ele armazena em uma lista de palavras isoladas

O modo paragraph está ligado para que o programe agrupe em blocos de palavras. 

Em fotos de baixa resolução, o EasyOCR tem dificuldade de detectar as palavras chaves para o reconhecimento de 
campos (NOME, DOC. IDENTIDADE)

"""

def export_text_to_file(text, file_name):
    with open(f'{file_name}.txt', 'w', encoding="utf-8") as f:
        f.writelines(text)

def extract_identity_words(words):
    for word in words.split(" "):
        if word[0].isdigit() and word[-1].isalpha():
            digits = "".join(filter(lambda x: x.isdigit(), word))
            agency = "".join(filter(lambda x: x.isalpha(), word))
            return digits, agency
    return None, None

def extract_cpf(words):
    cpf = ""
    for word in words.split():
        if len(cpf) >= 12:  # CPF already filled, no need to check further
            break
        if "." in word:
            word = word.replace(".", "")
        if ((len(word.split()) <= 14) and (len(word) == 3 and word.isdigit())) or ('-' in word):
            cpf += word
    return cpf

for i, each_cnh in enumerate(os.listdir(path_image), start=1):
    if each_cnh.endswith((".jpeg", ".jpg", ".png")):
        path = os.path.join(path_image, each_cnh)
        reader = easyocr.Reader(["pt"])

        # Transformo a imagem em escala de cinza para oferecer um maior contraste
        # img_grayscale = cv2.imread(path, 0) # The 0 flag is cv2.CV_LOAD_IMAGE_GRAYSCALE
        result = reader.readtext(path, detail=0, paragraph=True)
        print(f"Leitura da carteira:\n{result}")

        export_text_to_file(result, each_cnh)

        print(f"\nDados da carteira {i}:")
        # Delimitando os campos
        for each_piece in result:
            if "NOME" in each_piece:
                name = each_piece[4:].rsplit("DOC.")[0].strip()
                if len(name) == 0:
                    index_name = result.index(each_piece) + 1
                    name = result[index_name].rsplit("DOC.")[0].strip()
                print(f"Nome: {name}")
            if "IDENTIDADE" in each_piece:
                identity_digits, issuing_agency = extract_identity_words(each_piece)
                if identity_digits and issuing_agency:
                    print(f"Identidade: {identity_digits}\nÓrgão emissor: {issuing_agency}")
            if ("DATA" in each_piece) or ("NASCIMENTO" in each_piece):
                birth_date = next((word for word in each_piece.split(" ") if "/" in word), None)
                if birth_date:
                    print(f"Data de nascimento: {birth_date}")
            if "FILIAÇÃO" in each_piece:
                affiliation = each_piece[8:].strip().rsplit("PERMISSÃO")[0]
                print(f"Filiação: {affiliation}")
            if "REGISTRO" in each_piece:
                registration_digits = ""
                for word in each_piece.split(" "):
                    if len(word) == 11:
                        registration_digits = "".join(filter(lambda x: x.isdigit(), word))
                if registration_digits:
                    print(f"Registro: {registration_digits}")
            if "VALIDADE" in each_piece:
                validity_text = each_piece.rsplit("VALIDADE")[1].split()[-2]
                first_license = each_piece.rsplit("VALIDADE")[1].split()[-1]
                print(f"Validade: {validity_text}")
                print(f"1a Habilitação: {first_license}")
            if "CPF" in each_piece:
                cpf = extract_cpf(each_piece.rsplit("CPF")[1])
                print(f"CPF: {cpf}")