from config import get_db_connection_string
from selenium import webdriver
from selenium.webdriver.common.by import By
from datetime import datetime
from indices import Indice
from regiao import Regiao
from banco import PIndicadores
import time

def micei():
    # Inicializa o driver do Selenium usando o Chrome
    driver = webdriver.Chrome()

    # URL da página a ser acessada
    url = "https://indicadores.sistemaindustria.com.br/indicadores/externo/listaResultados.faces?cp=738663"

    # Acessa a URL
    acesso = driver.get(url)

    # Aguarda por 3 segundos para permitir o carregamento da página
    time.sleep(3)

    # Localiza o elemento da lupa e clica nele
    lupa = driver.find_element(by=By.ID, value="listaResultadoForm:dtResult:721:j_idt129")
    lupa.click()

    # Aguarda por mais 3 segundos para permitir o carregamento da próxima página
    time.sleep(3)

    # Localiza os elementos do valor e data
    valor = driver.find_element(by=By.XPATH, value="/html/body/div[2]/form[2]/div/div[2]/div/div/div[1]/span/div/div/div/div[3]/div[2]/table/tbody/tr[1]/td")
    data = driver.find_element(by=By.XPATH, value="/html/body/div[2]/form[2]/div/div[2]/div/div/div[1]/span/div/div/div/div[2]/div/table/tbody/tr[1]/td")

    # Converte a data para o formato desejado
    persistir = PIndicadores(get_db_connection_string())
    dataA = datetime.strptime(data.text, "%m/%Y").date()
    date_object = dataA.strftime("%Y-%m-%d")

    # Obtém a última data no banco de dados para o índice e região específicos
    dataB = persistir.ultimaData(Indice.indicador_de_confianca_industrial.value, Regiao.brasil.value)
    dataBanco = dataB.strftime("%Y-%m-%d")

    # Verifica se os dados já existem no banco de dados antes de realizar a inserção
    if dataBanco != date_object:
        # Insere os dados no banco de dados
        persistir.inserir(
            date=date_object,
            valor=str(valor.text),
            regiao=Regiao.brasil.value,
            tipo=Indice.indicador_de_confianca_industrial.value, 
        )
        print("ICEI atualizado com sucesso")
    else:
        print("ICEI já existe")

micei()
