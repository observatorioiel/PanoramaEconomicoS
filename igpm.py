from config import get_db_connection_string
from selenium import webdriver
from selenium.webdriver.common.by import By
from datetime import datetime
from indices import Indice
from regiao import Regiao
from banco import PIndicadores
import time
import pandas as pd

def migpm():
    # URL de login
    urlLogin = "https://extra-ibre.fgv.br/autenticacao_produtos_licenciados/?ReturnUrl=%2fautenticacao_produtos_licenciados%2flista-produtos.aspx"

    # Inicializa o driver do Selenium usando o Chrome
    driver = webdriver.Chrome()

    # Acessa a URL de login
    driver.get(urlLogin)

    # Aguarda 3 segundos para permitir o carregamento da página
    time.sleep(3)

    # Clica no botão de login
    login = driver.find_element(by=By.XPATH, value="/html/body/main/div/div/form/div[3]/div/div/div[2]/div[3]/a[2]")
    login.click()

    # Abre o menu
    abrir_menu = driver.find_element(by=By.ID, value="dlsCatalogoFixo_imbOpNivelUm_0")
    abrir_menu.click()

    # Aguarda 3 segundos
    time.sleep(3)

    # Seleciona a opção de Índice de Preços
    clicar_indiceprecos = driver.find_element(by=By.ID, value="dlsCatalogoFixo_imbOpNivelDois_1")
    clicar_indiceprecos.click()

    # Aguarda 3 segundos
    time.sleep(3)

    # Seleciona o índice específico (IGPM)
    clicar_indice = driver.find_element(by=By.ID, value="dlsMovelCorrente_imbIncluiItem_1")
    clicar_indice.click()

    # Aguarda 3 segundos
    time.sleep(3)

    # Fecha o menu
    fechar = driver.find_element(by=By.ID, value="butCatalogoMovelFecha")
    fechar.click()

    # Aguarda 3 segundos
    time.sleep(3)

    # Seleciona a ferramenta de variação
    varicao = driver.find_element(by=By.ID, value="cphConsulta_chkFerramenta1")
    varicao.click()

    # Aguarda 3 segundos
    time.sleep(3)

    # Clica em visualizar resultados
    visualizar = driver.find_element(by=By.ID, value="cphConsulta_butVisualizarResultado")
    visualizar.click()

    # Aguarda 3 segundos
    time.sleep(3)

    # Encontrar o iframe que contém a tabela
    iframe = driver.find_element(by=By.ID, value="cphConsulta_ifrVisualizaConsulta")

    # Mudar para o contexto do iframe
    driver.switch_to.frame(iframe)

    # Localiza a tabela dentro do iframe
    tabela = driver.find_element(By.XPATH, "/html/body/form/table/tbody/tr[4]/td/table/tbody/tr/td/table[1]/tbody/tr[2]")

    # Encontrar as células (td) dentro da tabela
    valores = tabela.find_elements(By.TAG_NAME, "td")

    # Inicializa uma lista para armazenar os dados
    dados = []
    linha_atual = []

    # Percorre os valores das células e organiza em linhas
    for valor in valores:
        linha_atual.append(valor.text)
        
        # Se chegarmos ao final da linha, adicionamos à lista de dados e reiniciamos a linha_atual
        if len(linha_atual) == 3:
            dados.append(linha_atual)
            linha_atual = []

    # Cria um DataFrame com os dados
    df = pd.DataFrame(dados)

    # Exibe o DataFrame
    print(df)

    # Fecha o driver do Selenium
    driver.quit()

    # Converte a data para o formato desejado
    dataA = datetime.strptime(df[0][0], "%m/%Y").date()
    
    # Conecta ao banco de dados
    persistir = PIndicadores(get_db_connection_string())

    # Formata a data e obtém a última data no banco de dados
    date_object = dataA.strftime("%Y-%m-%d")
    dataB = persistir.ultimaData(Indice.indicador_geral_de_precos_mercado.value, Regiao.brasil.value)
    dataBanco = dataB.strftime("%Y-%m-%d")

    # Verifica se os dados já existem no banco de dados antes de realizar a inserção
    if dataBanco != date_object:
        # Insere os dados no banco de dados
        persistir.inserir(
            date=date_object,
            valor=str(df[2][0]),
            regiao=Regiao.brasil.value,
            tipo=Indice.indicador_geral_de_precos_mercado.value, 
        )
        print("IGPM Atualizado com sucesso!")

    else:
        print("IGPM Já Existe")


migpm()
    

