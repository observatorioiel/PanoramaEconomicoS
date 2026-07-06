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

        # Link para o site de exportações do Brasil
        link_label = QLabel('<a href="https://comexstat.mdic.gov.br/pt/geral/136826">Brasil Exportação</a>')
        link_label.setOpenExternalLinks(True)
        layout.addWidget(link_label)

        # Entrada para as exportações do Brasil
        self.valor_brasil_exp = QLabel("Brasil Exportações:")
        layout.addWidget(self.valor_brasil_exp)
        self.entry_brasil_exportacao = QLineEdit()
        layout.addWidget(self.entry_brasil_exportacao)

        # Link para o site de exportações de Goiás
        link_label = QLabel('<a href="https://comexstat.mdic.gov.br/pt/geral/136827">Goiás exportação</a>')
        link_label.setOpenExternalLinks(True)
        layout.addWidget(link_label)

        # Entrada para as exportações de Goiás
        self.goias_exp = QLabel("Goiás Exportações:")
        layout.addWidget(self.goias_exp)
        self.entry_goias_exp = QLineEdit()
        layout.addWidget(self.entry_goias_exp)

        # Calendário para selecionar a data
        self.data_label = QLabel("Selecione a Data:")
        layout.addWidget(self.data_label)
        self.calendar_widget = QCalendarWidget(self)
        layout.addWidget(self.calendar_widget)

        # Botão para enviar o formulário
        self.botao_enviar = QPushButton("Enviar")
        layout.addWidget(self.botao_enviar)
        self.botao_enviar.clicked.connect(self.submit_form)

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
        brasil = self.entry_brasil_exportacao.text()
        goias = self.entry_goias_exp.text()

        # Verifica se todos os campos foram preenchidos
        if not brasil or not goias or not data:
            QMessageBox.warning(self, "Erro", "Por favor, preencha todos os campos.")
            return

        # Pergunta ao usuário se deseja enviar os dados
        resposta = QMessageBox.question(self, "Confirmação", "Deseja enviar os dados?")
        if resposta == QMessageBox.Yes:
            # Chama a função pcomex para persistir os dados
            pcomex(data, Indice.exportacoes.value, brasil, goias)
            QMessageBox.information(self, "Sucesso", "Dados salvos com sucesso.")
            self.close()

if __name__ == "__main__":
    # Configuração da aplicação PyQt
    app = QApplication(sys.argv)
    formulario = Formulario()
    formulario.show()
    sys.exit(app.exec_())