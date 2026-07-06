import sys
from PyQt5.QtWidgets import QApplication, QMainWindow, QLabel, QLineEdit, QPushButton, QMessageBox, QVBoxLayout, QWidget, QDateEdit, QCalendarWidget
from PyQt5.QtCore import Qt
from cub import dadosCub

class Formulario(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Formulário")

        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        layout = QVBoxLayout()
        layout.setContentsMargins(10, 10, 10, 10)
        central_widget.setLayout(layout)

        # Link para os dados CUB
        link_label = QLabel('<a href="https://www.sinduscongoias.com.br/index.php/cub-custo-unitario-basico">DADOS CUB</a>')
        link_label.setOpenExternalLinks(True)
        layout.addWidget(link_label)

        # Entrada para o valor do CUB
        self.valor_cub_label = QLabel("Valor CUB:")
        layout.addWidget(self.valor_cub_label)
        self.entry_valor_cub = QLineEdit()
        layout.addWidget(self.entry_valor_cub)

        # Entrada para o CUB Mensal
        self.cub_mensal_label = QLabel("CUB MENSAL:")
        layout.addWidget(self.cub_mensal_label)
        self.entry_cub_mensal = QLineEdit()
        layout.addWidget(self.entry_cub_mensal)

        # Entrada para o CUB Anual (12 meses)
        self.cub_anual_label = QLabel("CUB ANUAL (12 meses):")
        layout.addWidget(self.cub_anual_label)
        self.entry_cub_anual = QLineEdit()
        layout.addWidget(self.entry_cub_anual)

        # Entrada para o CUB Anual Acumulado
        self.cub_anual_acumulado_label = QLabel("CUB ANUAL (acumulado no ano):")
        layout.addWidget(self.cub_anual_acumulado_label)
        self.entry_cub_anual_acumulado = QLineEdit()
        layout.addWidget(self.entry_cub_anual_acumulado)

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
        self.entry_valor_cub.returnPressed.connect(self.entry_cub_mensal.setFocus)
        self.entry_cub_mensal.returnPressed.connect(self.entry_cub_anual.setFocus)
        self.entry_cub_anual.returnPressed.connect(self.entry_cub_anual_acumulado.setFocus)
        self.entry_cub_anual_acumulado.returnPressed.connect(self.botao_enviar.click)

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
        cub = self.entry_valor_cub.text()
        anual = self.entry_cub_anual.text()
        anualAcumulado = self.entry_cub_anual_acumulado.text()
        mensal = self.entry_cub_mensal.text()

        # Verifica se todos os campos foram preenchidos
        if not cub or not anual or not mensal or not anualAcumulado or not data:
            QMessageBox.warning(self, "Erro", "Por favor, preencha todos os campos.")
            return

        # Pergunta ao usuário se deseja enviar os dados
        resposta = QMessageBox.question(self, "Confirmação", "Deseja enviar os dados?")
        if resposta == QMessageBox.Yes:
            # Chama a função dadosCub para persistir os dados
            dadosCub(cub, mensal, anual, anualAcumulado, data)
            QMessageBox.information(self, "Sucesso", "Dados salvos com sucesso.")
            self.close()

if __name__ == "__main__":
    # Configuração da aplicação PyQt
    app = QApplication(sys.argv)
    formulario = Formulario()
    formulario.show()
    sys.exit(app.exec_())