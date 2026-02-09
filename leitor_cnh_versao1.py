import easyocr
import numpy
import os
import cv2

# Constants for maintainability
NAME_FIELD = "NOME"
IDENTITY_FIELD = "IDENTIDADE"
FILIA_FIELD = "FILIAÇÃO"
DOC = "DOC."
REGISTER_FIELD = "REGISTRO"
VALIDITY_FIELD = "VALIDADE"
CPF_FIELD = "CPF"
DATA_OR_BIRTH = ("DATA", "NASCIMENTO")

# Retrieve path from environment variable or configuration file for portability
path_image = os.getenv("EASYOCR_CNH_PATH", "C://Users//NZ366ES//OneDrive - EY//Documents//Projeto Interno - Ciencia de Dados//EasyOCR//pictures//cnh")

"""
Pelos testes realizados, o EasyOCR le as imagens de cima pra baixo e de esquerda para direita

O resultado ele armazena em uma lista de palavras isoladas

O modo paragraph está ligado para que o programe agrupe em blocos de palavras. 

Em fotos de baixa resolução, o EasyOCR tem dificuldade de detectar as palavras chaves para o reconhecimento de 
campos (NOME, DOC. IDENTIDADE)

"""

def export_text_to_file(text, file_name):
    sanitized_text = [line for line in text if line.isprintable()]  # Validate & sanitize captured data
    file_name = os.path.splitext(file_name)[0]  # Ensure no double extensions
    with open(f'{file_name}.txt', 'w', encoding="utf-8") as f:
        f.writelines("\n".join(sanitized_text))  # Write sanitized data

def extract_identity_words(words):
    def split_word(word):
        digits = "".join(filter(lambda x: x.isdigit(), word))
        agency = "".join(filter(lambda x: x.isalpha(), word))
        return digits, agency
    
    for word in words.split(" "):
        if word[0].isdigit() and word[-1].isalpha():
            return split_word(word)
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

# Store file list outside loop for performance
file_list = [file for file in os.listdir(path_image) if file.endswith((".jpeg", ".jpg", ".png"))]

# Instantiate the reader once outside loop for better performance
reader = easyocr.Reader(["pt"])

for i, each_cnh in enumerate(file_list, start=1):
    path = os.path.join(path_image, each_cnh)

    # Transformo a imagem em escala de cinza para oferecer um maior contraste
    result = reader.readtext(path, detail=0, paragraph=True)
    print(f"Leitura da carteira:\n{result}")

    export_text_to_file(result, each_cnh)

    print(f"\nDados da carteira {i}:")
    # Delimitando os campos
    for each_piece in result:
        if NAME_FIELD in each_piece:
            name = each_piece.split(NAME_FIELD, 1)[-1].split(DOC, 1)[0].strip() or None
            if not name:
                idx = result.index(each_piece) + 1
                if idx < len(result):
                    name = result[idx].split(DOC, 1)[0].strip()
            print(f"Nome: {name}")
        if IDENTITY_FIELD in each_piece:
            identity_digits, issuing_agency = extract_identity_words(each_piece)
            if identity_digits and issuing_agency:
                print(f"Identidade: {identity_digits}\nÓrgão emissor: {issuing_agency}")
        if any(data in each_piece for data in DATA_OR_BIRTH):
            birth_date = next((word for word in each_piece.split(" ") if "/" in word), None)
            if birth_date:
                print(f"Data de nascimento: {birth_date}")
        if FILIA_FIELD in each_piece:
            affiliation = each_piece.split(FILIA_FIELD, 1)[-1].split("PERMISSÃO", 1)[0].strip()
            print(f"Filiação: {affiliation}")
        if REGISTER_FIELD in each_piece:
            registration_digits = "".join(filter(lambda x: x.isdigit(), 
                                                 [word for word in each_piece.split() if len(word) == 11]))
            if registration_digits:
                print(f"Registro: {registration_digits}")
        if VALIDITY_FIELD in each_piece:
            validity_text, first_license = (each_piece.rsplit(VALIDITY_FIELD, 1)[-1].split()[-2:])
            print(f"Validade: {validity_text}")
            print(f"1a Habilitação: {first_license}")
        if CPF_FIELD in each_piece:
            cpf = extract_cpf(each_piece.rsplit(CPF_FIELD, 1)[-1])
            print(f"CPF: {cpf}")