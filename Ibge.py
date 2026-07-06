from config import get_db_connection_string
import requests
from regiao import Regiao
from indices import Indice
from datetime import datetime
from banco import PIndicadores

def organizarRegiao(data):
    # Função para padronizar e mapear regiões
    data = data.strip().lower()
    if data == "goiânia (go)":
        return Regiao.goiania.value
    elif data == "brasil":
        return Regiao.brasil.value
    elif data == "goiás":
        return Regiao.goias.value

def consumir_api(url):
    # Função para consumir uma API e retornar os dados em formato JSON
    response = requests.get(url)
    if response.status_code == 200:
        data = response.json()
        return data
    else:
        print("Erro ao fazer a requisição:", response.status_code)
        return None
    
def mibge():
    # URLs para diferentes índices econômicos do IBGE
    urls = {
        Indice.producao_fisica_industrial.value: "https://apisidra.ibge.gov.br/values/t/8888/n1/all/n3/52/v/11601/p/last%201/c544/129314/d/v11601%201",
        Indice.indicador_nacional_de_precos_ao_consumidor_amplo.value: "https://apisidra.ibge.gov.br/values/t/7060/n1/all/n6/5208707/v/63/p/last%201/c315/7169/d/v63%202",
        Indice.indice_nacional_de_precos_ao_consumidor.value: "https://apisidra.ibge.gov.br/values/t/7063/n1/all/n6/5208707/v/44/p/last%201/c315/7169/d/v44%202",
        Indice.taxa_de_desocupacao.value: "https://apisidra.ibge.gov.br/values/t/6468/n1/all/n3/52/v/4099/p/last%201/d/v4099%201"
    }
    
    valores_desejados = []
    
    # Iteração sobre os índices e URLs
    for indices, url in urls.items():
        try:
            response = requests.get(url)
            if response.status_code == 200:
                dados_json = response.json()
                
                # Iteração sobre os dados recebidos da API
                for dicionario in dados_json[1:]:
                    valor_d3c = datetime.strptime(dicionario.get("D3C", ""), '%Y%m').date()
                    valor_v = dicionario.get("V", "")
                    valor_d1n = dicionario.get("D1N", "")
                    
                    # Adiciona os dados desejados à lista de valores
                    valores_desejados.append({"D3C": valor_d3c, "V": valor_v.replace(".", ","), "D1N": organizarRegiao(valor_d1n), "Indice": indices})
            else:
                print(f"Erro ao fazer a solicitação: Código de status {response.status_code}")
        except requests.exceptions.RequestException as e:
            print(f"Erro na solicitação: {e}")

    # Inicializa a conexão com o banco de dados
    persistir = PIndicadores(get_db_connection_string())
    
    # Iteração sobre os valores desejados
    for valor in valores_desejados:
        # Obtém a última data no banco de dados para o índice e região específicos
        dataB = persistir.ultimaData(valor['Indice'], valor['D1N'])
        date_object = valor['D3C'].strftime("%Y-%m-%d")
        dataBanco = dataB.strftime("%Y-%m-%d")
        
        # Verifica se os dados já existem no banco de dados e se o valor não é nulo
        if dataBanco != date_object and valor['V'] != ",,,":
            # Insere os dados no banco de dados
            persistir.inserir(date_object, valor['V'], valor['D1N'], valor['Indice'])
            print(f"Inserido com sucesso: {valor['Indice']}")
        else:
            print(f"Dado IBGE {valor['Indice']}, {valor['V']} já existe!")
            if valor['V'] == ",,,":
                print("Valor Nulo")
mibge()