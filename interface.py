import easyocr
from PyQt6.QtWidgets import QFileDialog, QProgressBar, QLineEdit, QWidget, QPushButton, QMessageBox
from PyQt6 import uic
from PIL import Image, ImageDraw
import os
import leitor_cnh_versao2 as func_cnh
import sys
import logging

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO)

class UI(QWidget):
    def __init__(self):
        super().__init__()

        self.path_foto = ""

        uic.loadUi("interface.ui", self)

        self.photoPathLineEdit = self.findChild(QLineEdit, "pathPhoto")
        self.loadPhotoButton = self.findChild(QPushButton, "pushButton")
        self.nameField = self.findChild(QLineEdit, "lineEdit_nome")
        self.idField = self.findChild(QLineEdit, "lineEdit_identidade")
        self.cpfField = self.findChild(QLineEdit, "lineEdit_cpf")
        self.birthDateField = self.findChild(QLineEdit, "lineEdit_dtNascimento")
        self.affiliationField = self.findChild(QLineEdit, "lineEdit_filiacao")
        self.categoryField = self.findChild(QLineEdit, "lineEdit_categoria")
        self.registrationField = self.findChild(QLineEdit, "lineEdit_numeroRegistro")
        self.validityField = self.findChild(QLineEdit, "lineEdit_validade")
        self.firstLicenseField = self.findChild(QLineEdit, "lineEdit_1ahabilitacao")
        self.progressBar = self.findChild(QProgressBar, "progressBar")

        self.initializeUI()

        self.loadPhotoButton.clicked.connect(self.loadPhoto)
        self.photoPathLineEdit.returnPressed.connect(self.loadPhotoFromLineEdit)

    def initializeUI(self):
        self.nameField.setEnabled(False)
        self.idField.setEnabled(False)
        self.cpfField.setEnabled(False)
        self.birthDateField.setEnabled(False)
        self.affiliationField.setEnabled(False)
        self.categoryField.setEnabled(False)
        self.registrationField.setEnabled(False)
        self.validityField.setEnabled(False)
        self.firstLicenseField.setEnabled(False)
        self.progressBar.setVisible(False)

    def loadPhoto(self):
        self.path_foto = QFileDialog.getOpenFileName(self, 'Abrir arquivo',
                                    os.getcwd(),"Image files (*.jpg *.gif *.png)")
        self.photoPathLineEdit.setText(self.path_foto[0])
        self.progressBar.setVisible(True)
        self.processLicense(self.path_foto[0])

    def loadPhotoFromLineEdit(self):
        if os.path.exists(self.photoPathLineEdit.text()):
            self.path_foto = self.photoPathLineEdit.text()
            self.progressBar.setVisible(True)
            self.processLicense(self.path_foto)
        else:
            QMessageBox.warning(self, "Atenção", "Diretório inválido")
            self.path_foto = ""
            self.photoPathLineEdit.setText("")

    def processLicense(self, path):
        self.nameField.setText("")
        self.idField.setText("")
        self.cpfField.setText("")
        self.birthDateField.setText("")
        self.affiliationField.setText("")
        self.categoryField.setText("")
        self.registrationField.setText("")
        self.validityField.setText("")
        self.firstLicenseField.setText("")
        self.progressBar.setValue(20)

        img_tratada = func_cnh.tratamento_carteira(path)
        self.progressBar.setValue(25)

        reader = easyocr.Reader(["pt"])
        logger.info("Delimitando os campos da carteira...")
        borda = reader.readtext(img_tratada, detail=1, paragraph=False)
        self.progressBar.setValue(30)
        img = Image.open(img_tratada)
        self.progressBar.setValue(35)
        cnh_with_border = func_cnh.draw_boxes(img, borda)
        self.progressBar.setValue(40)
        cnh_with_border.show()
        self.progressBar.setValue(50)

        logger.info("Convertendo imagem a carteira para texto...")
        result = reader.readtext(path, detail=0, paragraph=False)
        
        # Added validation for content
        safe_result = [line for line in result if line.isprintable()]
        result_text = ' '.join(safe_result)

        self.progressBar.setValue(70)

        logger.info("Exportando a carteira em texto no arquivo...")
        dynamic_file_name = os.path.join(os.getcwd(), "output.txt")
        func_cnh.exporta_cnh_texto(result_text, dynamic_file_name)
        self.progressBar.setValue(80)

        logger.info("Escaneando campos da carteira...")
        func_cnh.scanner_carteira(result_text)
        self.progressBar.setValue(90)

        self.nameField.setText(func_cnh.dict_campos.get("nome"))
        self.idField.setText(f"{str(func_cnh.dict_campos.get('rg'))} {func_cnh.dict_campos.get('org_emissor')}")
        self.cpfField.setText(func_cnh.dict_campos.get("cpf"))
        self.birthDateField.setText(func_cnh.dict_campos.get("dt_nascimento"))
        self.affiliationField.setText(func_cnh.dict_campos.get("filiacao"))
        self.categoryField.setText(func_cnh.dict_campos.get("categoria"))
        self.registrationField.setText(str(func_cnh.dict_campos.get("no_registro")))
        self.validityField.setText(func_cnh.dict_campos.get("validade"))
        self.firstLicenseField.setText(func_cnh.dict_campos.get("primeirahabilitacao"))
        self.progressBar.setValue(100)

        QMessageBox.information(self, "Parabéns", "Carteira lida com sucesso")
        self.progressBar.setValue(0)
        self.progressBar.setVisible(False)

app = QApplication(sys.argv)
window = UI()
window.show()
sys.exit(app.exec())