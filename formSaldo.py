import sys
from PyQt5.QtWidgets import QApplication, QMainWindow, QLabel, QLineEdit, QPushButton, QMessageBox, QVBoxLayout, QWidget, QCalendarWidget
from datetime import datetime
from saldo_empregados_industria import saldoIndustria

class Formulario(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Formulário")

        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        layout = QVBoxLayout()
        layout.setContentsMargins(10, 10, 10, 10)
        central_widget.setLayout(layout)

        # Link para os dados CAGED
        link_label = QLabel('<a href="https://app.powerbi.com/view?r=eyJrIjoiNWI5NWI0ODEtYmZiYy00Mjg3LTkzNWUtY2UyYjIwMDE1YWI2IiwidCI6IjNlYzkyOTY5LTVhNTEtNGYxOC04YWM5LWVmOThmYmFmYTk3OCJ9&pageName=ReportSectionb52b07ec3b5f3ac6c749">DADOS CAGED</a>')
        link_label.setOpenExternalLinks(True)
        layout.addWidget(link_label)

        # Entrada para o saldo de empregados no Brasil
        self.saldo_empregados_brasil_label = QLabel("Saldo Empregados Brasil:")
        layout.addWidget(self.saldo_empregados_brasil_label)
        self.entry_saldo_empregados_brasil = QLineEdit()
        layout.addWidget(self.entry_saldo_empregados_brasil)

        # Entrada para o saldo de empregados em Goiás
        self.saldo_empregados_goias_label = QLabel("Saldo Empregados Goiás:")
        layout.addWidget(self.saldo_empregados_goias_label)
        self.entry_saldo_empregados_goias = QLineEdit()
        layout.addWidget(self.entry_saldo_empregados_goias)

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
        self.entry_saldo_empregados_brasil.returnPressed.connect(self.entry_saldo_empregados_goias.setFocus)
        self.entry_saldo_empregados_goias.returnPressed.connect(self.botao_enviar.click)

        # Configuração da janela
        self.setGeometry(400, 400, 250, 250)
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
        saldo_empregados_brasil = self.entry_saldo_empregados_brasil.text()
        saldo_empregados_goias = self.entry_saldo_empregados_goias.text()

        # Verifica se todos os campos foram preenchidos
        if not saldo_empregados_brasil or not saldo_empregados_goias or not data:
            QMessageBox.warning(self, "Erro", "Por favor, preencha todos os campos.")
            return

        # Chama a função saldoIndustria para persistir os dados
        saldoIndustria(saldo_empregados_brasil, saldo_empregados_goias, data)

        QMessageBox.information(self, "Sucesso", "Dados salvos com sucesso.")
        self.close()

if __name__ == "__main__":
    # Configuração da aplicação PyQt
    app = QApplication(sys.argv)
    formulario = Formulario()
    formulario.show()
    sys.exit(app.exec_())