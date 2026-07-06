from config import get_db_connection_string
from selenium import webdriver
from selenium.webdriver.common.by import By
from datetime import datetime
from indices import Indice
from regiao import Regiao
from banco import PIndicadores
import time
import pandas as pd

def micc():
    # URL de login
    urlLogin = "https://extra-ibre.fgv.br/autenticacao_produtos_licenciados/?ReturnUrl=%2fautenticacao_produtos_licenciados%2flista-produtos.aspx"

    # Inicializa o driver do Selenium
    driver = webdriver.Chrome()

    # Navega até a página de login
    driver.get(urlLogin)
    time.sleep(3)

    # Realiza login na página
    login = driver.find_element(by=By.XPATH, value="/html/body/main/div/div/form/div[3]/div/div/div[2]/div[3]/a[2]")
    login.click()
    time.sleep(3)

    # Navega pelos menus para chegar ao ICC
    abrir_menu = driver.find_element(by=By.ID, value="dlsCatalogoFixo_imbOpNivelUm_0")
    abrir_menu.click()
    time.sleep(3)
    clicar_sondagem = driver.find_element(by=By.ID, value="dlsCatalogoFixo_imbOpNivelDois_8")
    clicar_sondagem.click()
    time.sleep(3)
    clicar_indice = driver.find_element(by=By.ID, value="dlsMovelCorrente_imbIncluiItem_0")
    clicar_indice.click()
    time.sleep(3)
    fechar = driver.find_element(by=By.ID, value="butCatalogoMovelFecha")
    fechar.click()
    time.sleep(3)
    varicao = driver.find_element(by=By.ID, value="cphConsulta_chkFerramenta1")
    varicao.click()
    time.sleep(3)
    visualizar = driver.find_element(by=By.ID, value="cphConsulta_butVisualizarResultado")
    visualizar.click()
    time.sleep(3)

    # Encontra o iframe e muda para o contexto do iframe
    iframe = driver.find_element(by=By.ID, value="cphConsulta_ifrVisualizaConsulta")
    driver.switch_to.frame(iframe)

    # Encontra a tabela no iframe
    tabela = driver.find_element(By.XPATH, "/html/body/form/table/tbody/tr[4]/td/table/tbody/tr/td/table[1]/tbody/tr[2]")

    # Encontra as células (td) dentro da tabela
    valores = tabela.find_elements(By.TAG_NAME, "td")

    dados = []
    linha_atual = []

    # Itera sobre os valores encontrados na tabela
    for valor in valores:
        linha_atual.append(valor.text)
        
        # Se a linha atual tiver 3 elementos (colunas), adiciona à lista de dados e reinicia a linha
        if len(linha_atual) == 3:
            dados.append(linha_atual)
            linha_atual = []

    # Cria um DataFrame pandas com os dados extraídos
    df = pd.DataFrame(dados)

    # Fecha o driver do Selenium
    driver.quit()
      
    # Converte a data para o formato desejado
    dataA = datetime.strptime(df[0][0], "%m/%Y").date()

    # Inicializa a conexão com o banco de dados
    persistir = PIndicadores(get_db_connection_string())
    date_object = dataA.strftime("%Y-%m-%d")

    # Obtém a última data no banco de dados para o índice e região específicos
    dataB = persistir.ultimaData(Indice.indicador_de_confianca_do_consumidor.value, Regiao.brasil.value)
    dataBanco = dataB.strftime("%Y-%m-%d")

    # Verifica se os dados já existem no banco de dados
    if dataBanco != date_object:
        # Insere os dados no banco de dados
        persistir.inserir(
            date=date_object,
            valor=str(df[2][0]),
            regiao=Regiao.brasil.value,
            tipo=Indice.indicador_de_confianca_do_consumidor.value, 
        )
        print("ICC atualizado com sucesso")
    else:
        print("ICC já existe")

# Exemplo de chamada da função micc
micc()
