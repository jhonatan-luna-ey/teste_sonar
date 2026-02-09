import easyocr
import re
from datetime import datetime
from PIL import Image, ImageDraw
import cv2 as cv
import numpy as np

PATH_IMAGE = "C://Users//NZ366ES//OneDrive - EY//Documents//Projeto Interno - Ciencia de Dados//EasyOCR//pictures//cnh"

PATTERN_NOME = r"(?im)NOME\s*(?P<nome>.+)\s*DOC."
PATTERN_RG = r"(?im)EMISSOR[A-Z\s]*(?P<rg>\d{6,9})\s*(?P<org_emissor>\w+)\s*CPF"
PATTERN_CPF = r"(?im)CPF.+(?P<cpf>\d{3}[\s|.]*\d{3}[\s|.]*\d{3}[\s|-]*\d{2}).+FILIA"
PATTERN_DTNASCIMENTO = r"(?im)(?P<dt_nascimento>\d{2}/\d{2}/\d{4})\s?FILIAÇÃO"
PATTERN_FILIACAO = r"(?im)FILIAÇÃO(?P<filiacao>.+)\s?PERMISSÃO"
PATTERN_NUM_REGISTRO = r"(?im)(?P<no_registro>\d{11})"
PATTERN_CAT_HAB = r"(?im)CAT. HAB..+(?P<categoria>\bAB\b|\bA\b|\bB\b|\bC\b|\bD\b|\bE\b)\s+"
PATTERN_VALIDADE_1A_HABILITACAO = r"(?im)VALIDADE[A-Z0-9ÇÃê\s]+(?P<validade>\d{2}/\d{2}/\d{4})\s?" \
                                  r"(?P<primeirahabilitacao>\d{2}/\d{2}/\d{4})"
PATTERN_STARTS_WITH_VALIDADE = r"(?im)VALIDADE.+"
CPF_LITERAL = "CPF"

dict_campos = {}

"""
Pelos testes realizados, o EasyOCR le as imagens de cima pra baixo e de esquerda para direita

O resultado ele armazena em uma lista de palavras isoladas

O modo paragraph está ligado para que o programe agrupe em blocos de palavras. 

Em fotos de baixa resolução, o EasyOCR tem dificuldade de detectar as palavras chaves para o reconhecimento de 
campos (NOME, DOC. IDENTIDADE)

"""
def draw_boxes(image, bounds, color='red', width=5):
    """
    Desenha borda das fotos de onde ele detectou texto na cnh
    :param image:
    :param bounds:
    :param color:
    :param width:
    :return:
    """
    draw = ImageDraw.Draw(image)
    for bound in bounds:
        p0, p1, p2, p3 = bound[0]
        draw.line([*p0, *p1, *p2, *p3, *p0], fill=color, width=width)
    return image

def exporta_cnh_texto(texto, nome_arquivo):
    with open(f'{nome_arquivo}.txt', 'w', encoding="ISO-8859-1") as f:
        f.writelines(texto)

def ajeitar_cpf(cpf):
    PATTERN_CPF_GROUPED = r"(?im)CPF.+(?P<PartOne>\d{3})[\s|.]*(?P<PartTwo>\d{3})[\s|.]*(?P<PartThree>\d{3})[\s|-]*(?P<CheckDigit>\d{2}).+FILIA"
    PATTERN_CPF_FIXED = r"\g<PartOne>.\g<PartTwo>.\g<PartThree>-\g<CheckDigit>"
    return re.sub(PATTERN_CPF_GROUPED, PATTERN_CPF_FIXED, cpf)

def extrair_rg_org_emissor(match):
    for key, value in match.groupdict().items():
        logging.info(f"{key}:{value}")
        dict_campos[key] = value

def extrair_validade_1a_habilitacao(value):
    pattern_data = r"(?im)\d{2}/\d{2}/\d{4}"
    lista_datas = []

    try:
        for match in re.finditer(pattern_data, value):
            lista_datas.append(match.group(0).strip(' '))

        primeira_data = datetime.strptime(lista_datas[0], "%d/%m/%Y")
        segunda_data = datetime.strptime(lista_datas[1], "%d/%m/%Y")

        if primeira_data < segunda_data:
            logging.info(f"validade:{lista_datas[1]}")
            logging.info(f"primeirahabilitacao:{lista_datas[0]}")
            dict_campos["validade"] = lista_datas[1]
            dict_campos["primeirahabilitacao"] = lista_datas[0]
        else:
            logging.info(f"validade:{lista_datas[0]}")
            logging.info(f"primeirahabilitacao:{lista_datas[1]}")
            dict_campos["validade"] = lista_datas[0]
            dict_campos["primeirahabilitacao"] = lista_datas[1]
    except AttributeError:
        return ""

def limpa_nome(value):
    """
    :param value:
    :return: texto com letras minusculas, acentos e caracteres especiais removidos (erros de leitura do EasyOCR).
    Válido para campos que só aceita A-Z maiúsculos.
    """
    new_value = re.sub(r"[0-9a-z:;.çáéíóúâêîôû!@#$%^&*()]+", "", value)
    new_value = re.sub(r"\s{2,}", " ", new_value)
    return new_value

def scanner_carteira(texto):

    list_patterns = [PATTERN_NOME, PATTERN_RG, PATTERN_CPF,
                     PATTERN_FILIACAO, PATTERN_DTNASCIMENTO,
                     PATTERN_NUM_REGISTRO, PATTERN_CAT_HAB]

    for cada_pattern in list_patterns:
        for match in re.finditer(cada_pattern, texto):

            for key, value in match.groupdict().items():
                if key == "cpf":
                    logging.info(f"{key}:{ajeitar_cpf(value)}")
                    dict_campos[key] = ajeitar_cpf(value)
                    break
                elif (key == "nome") or (key == "filiacao"):
                    logging.info(f"{key}:{limpa_nome(value)}")
                    dict_campos[key] = limpa_nome(value)
                    break
                elif (key == "rg"):
                    extrair_rg_org_emissor(match)
                elif key in ["dt_nascimento", "no_registro", "categoria"]:
                    logging.info(f"{key}:{value}")
                    dict_campos[key] = value
                    break

    try:
        texto_validade = re.search(PATTERN_STARTS_WITH_VALIDADE, texto)
        extrair_validade_1a_habilitacao(texto_validade.group(0))
    except AttributeError:
        logging.info("Validade não encontrada!")

    logging.info("Leitura da carteira concluida!")

def converter_letras_vermelhas(path_imagem):
    """
    Este programa converte as letras escritas em vermelho para preto para melhor reconhecimento do EasyOCR
    :param path_imagem:
    :return: img - Imagem convertida com as letras pretas no lugar das vermelhas na CNH
    """
    logging.info("Começando o processamento da carteira...")
    img = Image.open(path_imagem)
    img = img.convert("RGB")

    d = np.array(img)

    # Condições para conversão de pixels vermelhos para preto.
    red_pixels = (d[:, :, 0] >= 120) & (d[:, :, 1] < 140) & (d[:, :, 2] < 140)
    d[red_pixels] = [0, 0, 0]

    img = Image.fromarray(d)
    img.save("imagem_tratada.jpg")
    logging.info("Carteira convertida com sucesso!")
    return img

def tratamento_carteira(path_cnh):
    """
    Este programa cria uma máscara da carteira em tom de cinza, eliminando o fundo da carteira
    para deixar os textos mais limpos utilizando adaptive threshold
    :param path_imagem:
    :return: img - Imagem convertida com as letras pretas no lugar das vermelhas na CNH
    """
    logging.info("Começando o tratamento da imagem da carteira...")
    img = cv.imread(path_cnh)

    gray = cv.cvtColor(img, cv.COLOR_BGR2GRAY)
    blurred = cv.GaussianBlur(gray, (7, 7), 0)

    mask = cv.adaptiveThreshold(blurred,
                                255,
                                cv.ADAPTIVE_THRESH_MEAN_C,
                                cv.THRESH_BINARY,
                                31,
                                10)

    output_path = os.getcwd() + "\\mask.jpg"
    cv.imwrite(output_path, mask)

    logging.info("Carteira tratada com sucesso!")
    return output_path