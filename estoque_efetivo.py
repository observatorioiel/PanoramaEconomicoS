from config import get_db_connection_string
from selenium import webdriver
from selenium.webdriver.common.by import By
from indices import Indice
from regiao import Regiao
from banco import PIndicadores
from datetime import datetime
import time

def mEstoque():
    # Inicializa um driver do Selenium usando o navegador Chrome
    driver = webdriver.Chrome()

    # URL do site que contém os indicadores
    url = "https://indicadores.sistemaindustria.com.br/indicadores/externo/listaResultados.faces?cp=738623"

    # Acessa a URL no navegador
    acesso = driver.get(url)

    # Aguarda 3 segundos para garantir que a página seja carregada completamente
    time.sleep(3)

    # Localiza o elemento da lupa e clica nela
    lupa = driver.find_element(by=By.ID, value="listaResultadoForm:dtResult:0:j_idt129")
    lupa.click()

    # Aguarda mais 3 segundos
    time.sleep(3)

    # Localiza os elementos de valor e data na página
    valor = driver.find_element(by=By.XPATH, value="/html/body/div[2]/form[2]/div/div[2]/div/div/div[1]/span/div/div/div/div[3]/div[2]/table/tbody/tr[1]/td")
    data = driver.find_element(by=By.XPATH, value="/html/body/div[2]/form[2]/div/div[2]/div/div/div[1]/span/div/div/div/div[2]/div/table/tbody/tr[1]/td")
    
    # Imprime o valor recuperado
    print(valor.text)

    # Converte a data para o formato desejado
    dataA = datetime.strptime(data.text, "%m/%Y").date()
    date_object = dataA.strftime("%Y-%m-%d")

    # Cria uma instância da classe PIndicadores para persistir os dados no banco de dados
    persistir = PIndicadores(get_db_connection_string())

    # Recupera a última data registrada no banco de dados para o indicador de estoque efetivo
    dataB = persistir.ultimaData(Indice.estoque_efetivo_em_relacao_ao_planejado_da_industria.value, Regiao.brasil.value)
    dataBanco = dataB.strftime("%Y-%m-%d")

    # Compara a data recuperada do site com a última data no banco de dados
    if date_object != dataBanco:
        # Insere os novos dados no banco de dados
        persistir.inserir(
            date=date_object,
            valor=str(valor.text),
            regiao=Regiao.brasil.value,
            tipo=Indice.estoque_efetivo_em_relacao_ao_planejado_da_industria.value, 
        )
        print("Estoque Efetivo Atualizado")
    else:
        print("Dado já existente!!")

# Chama a função mEstoque para executar o código
mEstoque()
