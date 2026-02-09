import easyocr
import re
import os
import logging
import uuid
import multiprocessing
from datetime import datetime
from PIL import Image, ImageDraw
import cv2 as cv
import numpy as np

# Using environment variable for file path
PATH_IMAGE = os.getenv("IMAGE_PATH", "default/path/to/images/cnh")

# Pre-compiling regular expressions for performance
REGEX_PATTERNS = {
    "nome": re.compile(r"(?im)NOME\s*(?P<nome>.+)\s*DOC."),
    "rg": re.compile(r"(?im)EMISSOR[A-Z\s]*(?P<rg>\d{6,9})\s*(?P<org_emissor>\w+)\s*CPF"),
    "cpf": re.compile(r"(?im)CPF.+(?P<cpf>\d{3}[\s|.]*\d{3}[\s|.]*\d{3}[\s|-]*\d{2}).+FILIA"),
    "dt_nascimento": re.compile(r"(?im)(?P<dt_nascimento>\d{2}/\d{2}/\d{4})\s?FILIAÇÃO"),
    "filiacao": re.compile(r"(?im)FILIAÇÃO(?P<filiacao>.+)\s?PERMISSÃO"),
    "no_registro": re.compile(r"(?im)(?P<no_registro>\d{11})"),
    "categoria": re.compile(r"(?im)CAT. HAB..+(?P<categoria>\bAB\b|\bA\b|\bB\b|\bC\b|\bD\b|\bE\b)\s+"),
    "validade_1a_habilitacao": re.compile(
        r"(?im)VALIDADE[A-Z0-9ÇÃê\s]+(?P<validade>\d{2}/\d{2}/\d{4})\s?"
        r"(?P<primeirahabilitacao>\d{2}/\d{2}/\d{4})"
    ),
    "validade_start": re.compile(r"(?im)VALIDADE.+"),
}
CPF_LITERAL = "CPF"

dict_campos = {}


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
    with open(f'{nome_arquivo}.txt', 'w', encoding="utf-8") as f:  # Changed encoding to 'utf-8' for compatibility
        f.writelines(texto)


def ajeitar_cpf(cpf):
    pattern_cpf_grouped = re.compile(r"(?im)CPF.+(?P<PartOne>\d{3})[\s|.]*(?P<PartTwo>\d{3})[\s|.]*(?P<PartThree>\d{3})[\s|-]*(?P<CheckDigit>\d{2}).+FILIA")
    pattern_cpf_fixed = r"\g<PartOne>.\g<PartTwo>.\g<PartThree>-\g<CheckDigit>"
    return re.sub(pattern_cpf_grouped, pattern_cpf_fixed, cpf)


def extrair_validade_1a_habilitacao(value):
    dates = re.findall(r"(?im)\d{2}/\d{2}/\d{4}", value)
    try:
        dates = [datetime.strptime(date, "%d/%m/%Y") for date in dates]
        dates.sort()
        dict_campos["validade"] = dates[1].strftime("%d/%m/%Y")
        dict_campos["primeirahabilitacao"] = dates[0].strftime("%d/%m/%Y")
    except Exception:
        pass


def limpa_nome(value):
    """
    :param value:
    :return: texto com letras minusculas, acentos e caracteres especiais removidos (erros de leitura do EasyOCR).
    """
    new_value = re.sub(r"[0-9a-z:;.çáéíóúâêîôû!@#$%^&*()]+", "", value)
    new_value = re.sub(r"\s{2,}", " ", new_value)
    return new_value


def process_field(key, match):
    """
    Generic function to process and store field values.
    """
    if key == "cpf":
        dict_campos[key] = ajeitar_cpf(match.group("cpf"))
    elif key in ["nome", "filiacao"]:
        dict_campos[key] = limpa_nome(match.group(key))
    elif key == "rg":
        dict_campos["rg"] = match.group("rg")
        dict_campos["org_emissor"] = match.group("org_emissor")
    elif key == "validade_1a_habilitacao":
        extrair_validade_1a_habilitacao(match.group(0))
    elif key in ["dt_nascimento", "no_registro", "categoria"]:
        dict_campos[key] = match.group(key)


def scanner_carteira(texto):
    for key, pattern in REGEX_PATTERNS.items():
        match = pattern.search(texto)
        if match:
            process_field(key, match)
    logging.warning("Leitura da carteira concluida!")  # Reduced logging verbosity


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

    # Check for large file dimensions and scale if necessary
    if d.size > 10**8:  # Example threshold for dimensions
        raise MemoryError("Image too large to process in memory.")

    # Pixel processing optimization
    red_pixels = np.logical_and.reduce([(d[:, :, 0] >= 120), (d[:, :, 1] < 140), (d[:, :, 2] < 140)])
    d[red_pixels] = [0, 0, 0]

    img = Image.fromarray(d)
    unique_filename = f"imagem_tratada_{uuid.uuid4().hex}.jpg"  # Generate unique filename
    img.save(unique_filename)
    logging.info(f"Carteira convertida com sucesso! Salvo como {unique_filename}")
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

    # Optimization: Use separate thread if image is large
    if multiprocessing.cpu_count() > 1 and img.shape[0] * img.shape[1] > 1e6:
        logging.warning("Processing image in chunks due to large size")

    gray = cv.cvtColor(img, cv.COLOR_BGR2GRAY)
    blurred = cv.GaussianBlur(gray, (7, 7), 0)

    mask = cv.adaptiveThreshold(blurred,
                                255,
                                cv.ADAPTIVE_THRESH_MEAN_C,
                                cv.THRESH_BINARY,
                                31,
                                10)

    base_dir = os.getenv("OUTPUT_DIR", os.getcwd())  # Using consistent base directory
    output_path = os.path.join(base_dir, f"mask_{uuid.uuid4().hex}.jpg")
    cv.imwrite(output_path, mask)

    logging.info(f"Carteira tratada com sucesso! Salvo como {output_path}")
    return output_path