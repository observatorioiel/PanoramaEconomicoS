from config import get_db_connection_string
from selenium import webdriver
from selenium.webdriver.common.by import By
from indices import Indice
from regiao import  Regiao
from banco import PIndicadores
from datetime import datetime
import time

def mPerspectivaEmprego():
    # Inicializa o driver do Selenium usando o Chrome
    driver = webdriver.Chrome()

    # URL da página
    url = "https://indicadores.sistemaindustria.com.br/indicadores/externo/listaResultados.faces?cp=738623"

    # Acessa a URL
    acesso = driver.get(url)

    # Aguarda 3 segundos para permitir o carregamento da página
    time.sleep(3)

    # Clica no ícone de lupa para visualizar os detalhes do indicador
    lupa = driver.find_element(by=By.ID, value="listaResultadoForm:dtResult:7:j_idt129")
    lupa.click()

    # Aguarda 3 segundos
    time.sleep(3)

    # Encontra os elementos que contêm os valores desejados
    valor = driver.find_element(by=By.XPATH, value="/html/body/div[2]/form[2]/div/div[2]/div/div/div[1]/span/div/div/div/div[3]/div[2]/table/tbody/tr[1]/td")
    data = driver.find_element(by=By.XPATH, value="/html/body/div[2]/form[2]/div/div[2]/div/div/div[1]/span/div/div/div/div[2]/div/table/tbody/tr[1]/td")
    
    # Exibe os valores extraídos
    print(valor.text)
    print(data.text)

    # Converte a data para o formato desejado
    dataA = datetime.strptime(data.text, "%m/%Y").date()

    # Conecta ao banco de dados
    persistir = PIndicadores(get_db_connection_string())

    # Formata a data e obtém a última data no banco de dados
    date_object = dataA.strftime("%Y-%m-%d")
    dataB = persistir.ultimaData(Indice.perspectiva_de_emprego_na_industria.value, Regiao.brasil.value)
    dataBanco = dataB.strftime("%Y-%m-%d")

    # Verifica se os dados já existem no banco de dados antes de realizar a inserção
    if dataBanco != date_object:
        # Insere os dados no banco de dados
        persistir.inserir(
            date=date_object,
            valor=str(valor.text),
            regiao=Regiao.brasil.value,
            tipo=Indice.perspectiva_de_emprego_na_industria.value, 
        )
        print("Perspectiva de Emprego na Indústria atualizada com sucesso")
    else:
        print("Perspectiva de Emprego na Indústria já existe!")


mPerspectivaEmprego()

