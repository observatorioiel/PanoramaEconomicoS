import sys
from PyQt5.QtWidgets import QApplication, QMainWindow, QLabel, QLineEdit, QPushButton, QMessageBox, QVBoxLayout, QWidget, QDateEdit, QCalendarWidget
from PyQt5.QtCore import Qt
from pcomex import pcomex
from indices import Indice

class Formulario(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Formulário")

        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        layout = QVBoxLayout()
        layout.setContentsMargins(10, 10, 10, 10)
        central_widget.setLayout(layout)

        # Link para o site de importações do Brasil
        link_label = QLabel('<a href="http://comexstat.mdic.gov.br/pt/geral/100925">Brasil Importação</a>')
        link_label.setOpenExternalLinks(True)
        layout.addWidget(link_label)

        # Entrada para as importações do Brasil
        self.valor_brasil_imp = QLabel("Brasil Importação:")
        layout.addWidget(self.valor_brasil_imp)
        self.entry_brasil_importacao = QLineEdit()
        layout.addWidget(self.entry_brasil_importacao)

        # Link para o site de importações de Goiás
        link_label = QLabel('<a href="http://comexstat.mdic.gov.br/pt/geral/100927">Goiás Importação</a>')
        link_label.setOpenExternalLinks(True)
        layout.addWidget(link_label)

        # Entrada para as importações de Goiás
        self.goias_imp = QLabel("Goiás Importação:")
        layout.addWidget(self.goias_imp)
        self.entry_goias_imp = QLineEdit()
        layout.addWidget(self.entry_goias_imp)

        # Calendário para selecionar a data
        self.data_label = QLabel("Selecione a Data:")
        layout.addWidget(self.data_label)
        self.calendar_widget = QCalendarWidget(self)
        layout.addWidget(self.calendar_widget)

        # Botão para enviar o formulário
        self.botao_enviar = QPushButton("Enviar")
        layout.addWidget(self.botao_enviar)
        self.botao_enviar.clicked.connect(self.submit_form)

        # Configuração do retorno do teclado para os campos de entrada
        self.entry_brasil_importacao.returnPressed.connect(self.entry_brasil_importacao.setFocus)
        self.entry_goias_imp.returnPressed.connect(self.entry_goias_imp.setFocus)

        # Configuração da janela
        self.setGeometry(400, 400, 300, 400)
        self.center_on_screen()

    def center_on_screen(self):
        # Centraliza a janela na tela
        screen = QApplication.desktop().screenGeometry()
        width = screen.width()
        height = screen.height()
        self.setGeometry((width - self.width()) // 2, (height - self.height()) // 2, self.width(), self.height())

    def submit_form(self):
        # Obtém a data selecionada no calendário
        data = self.calendar_widget.selectedDate().toPyDate()
        brasil = self.entry_brasil_importacao.text()
        goias = self.entry_goias_imp.text()

        # Verifica se todos os campos foram preenchidos
        if not brasil or not goias or not data:
            QMessageBox.warning(self, "Erro", "Por favor, preencha todos os campos.")
            return

        # Pergunta ao usuário se deseja enviar os dados
        resposta = QMessageBox.question(self, "Confirmação", "Deseja enviar os dados?")
        if resposta == QMessageBox.Yes:
            # Chama a função pcomex para persistir os dados
            pcomex(data, Indice.importacoes.value, brasil, goias)
            QMessageBox.information(self, "Sucesso", "Dados salvos com sucesso.")
            self.close()

if __name__ == "__main__":
    # Configuração da aplicação PyQt
    app = QApplication(sys.argv)
    formulario = Formulario()
    formulario.show()
    sys.exit(app.exec_())