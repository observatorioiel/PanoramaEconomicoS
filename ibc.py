from config import get_db_connection_string
import requests
from banco import PIndicadores
from datetime import datetime
from indices import Indice
from regiao import Regiao

def converter(string_numero):
    # Converte uma string representando um número em um valor float
    numero_float = float(string_numero)
    return numero_float

def consumir_api(url):
    # Faz uma requisição à API e retorna os dados em formato JSON se a resposta for bem-sucedida
    response = requests.get(url)

    if response.status_code == 200:
        data = response.json()
        return data
    else:
        print("Erro ao fazer a requisição:", response.status_code)
        return None

def mibc():
    # URL da API para obter dados do MIBC (Média IBC-Br Comercial)
    url = "https://api.bcb.gov.br/dados/serie/bcdata.sgs.24364/dados?formato=json"
    
    # Consumir dados da API
    dados = consumir_api(url)
    print(dados[-1])
    print(dados[-2])
    print(dados[-3])

    # Calcular o valorReal
    valorReal = round((converter(dados[-1]['valor']) /converter(dados[-2]['valor'])- 1) * 100, 2)
    print(valorReal)

    # Obter a data da penúltima entrada nos dados
    dataA = datetime.strptime(dados[-1]['data'], "%d/%m/%Y").date()

    persistir = PIndicadores(get_db_connection_string())

    # Converter a data para o formato desejado
    date_object = dataA.strftime("%Y-%m-%d")

    # Obter a última data no banco de dados para o índice de atividade econômica no Brasil
    dataB = persistir.ultimaData(Indice.indice_de_atividade_economica.value, Regiao.brasil.value)
    dataBanco = dataB.strftime("%Y-%m-%d")

    # Formatar o valor como string substituindo ponto por vírgula
    string_numero = str(valorReal)
    valor = string_numero.replace(".", ",")

    # Verificar se os dados já existem no banco de dados para a data atual
    if dataBanco != date_object:
        # Inserir os dados no banco de dados se não existirem
        persistir.inserir(
            date=date_object,
            valor=valor,
            regiao=Regiao.brasil.value,
            tipo=Indice.indice_de_atividade_economica.value,
        )
        print("Atividade Econômica Atualizada")
    else:
        print("Dado Existente")


mibc()