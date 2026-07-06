from config import get_db_connection_string
import requests
from bs4 import BeautifulSoup
from urllib.request import urlopen
import pandas as pd
from datetime import datetime
import ssl
import json
from indices import Indice
from regiao import Regiao
from banco import PIndicadores
from urllib3.exceptions import InsecureRequestWarning

# Desative as mensagens de aviso sobre solicitações inseguras
ssl._create_default_https_context = ssl._create_unverified_context
requests.packages.urllib3.disable_warnings(category=InsecureRequestWarning)

def cath_dados(num_api, num_url, id_serie_target):
    ###########################################################################
    # CARTAO
    url = 'http://api.comexstat.mdic.gov.br/pt/comex-vis/{0}'.format(num_api)
    response = requests.get(url, verify=False)
    soup = BeautifulSoup(urlopen(url), "html.parser") 
    all_urls = json.loads(str(soup)) 
    url_page = all_urls['data'][num_url]['url'].replace('http://b', 'https://b')

    print(url_page)

    response = requests.get(url_page, verify=False)
    soup = BeautifulSoup(response.content, 'html.parser')
  
    importacoes_porcentagem = soup.find_all(class_="count_bottom")[1].text.strip().split("%")[0]
    importacoes_referencia = soup.find_all(class_="count_bottom")[1].text.strip()[-19:]
    exportacoes_porcentagem = soup.find_all(class_="count_bottom")[0].text.strip().split("%")[0]
    exportacoes_referencia = soup.find_all(class_="count_bottom")[0].text.strip()[-19:]

    ################### referencia
    # Formato Jan-Mai/2020
    exportacoes_referencia = (exportacoes_referencia.replace("  ", " ").replace(exportacoes_referencia[-5:], '').replace(exportacoes_referencia[9:-5], "/"+exportacoes_referencia[10:-5]))[1:]
    importacoes_referencia = (importacoes_referencia.replace("  ", " ").replace(importacoes_referencia[-5:], '').replace(importacoes_referencia[9:-5], "/"+importacoes_referencia[10:-5]))[1:]
  
    # Formato Mai 2020 - Mai 2021
    importacoes_referencia = importacoes_referencia.split('-')[-1]
    importacoes_referencia = importacoes_referencia.split('/')
    importacoes_referencia = importacoes_referencia[0]+' '+ str(int(importacoes_referencia[1])-1) + ' - ' + importacoes_referencia[0]+' '+importacoes_referencia[1]
  
    exportacoes_referencia = exportacoes_referencia.split('-')[1]             
    exportacoes_referencia = exportacoes_referencia.split('/')
    exportacoes_referencia = exportacoes_referencia[0]+' '+ str(int(exportacoes_referencia[1])-1) + ' - ' + exportacoes_referencia[0]+' '+exportacoes_referencia[1]

    ###########################################################################
    # SERIE
    dados_series = soup.select(id_serie_target)
    dados_series = dados_series[0].find('script', type='application/json') 

    now = datetime.now()
    ano_atual = now.year
    ano_anterior = ano_atual - 1

    json_serie_page = json.loads(dados_series.contents[0])
  
    dados_exp = []
    dados_imp = []

    for item in range(len(json_serie_page['x']['data'])):
        ano = int(json_serie_page['x']['data'][item]['CO_ANO'])
        tipo = json_serie_page['x']['data'][item]["TIPO"]
        if (ano == ano_anterior or ano == ano_atual) and tipo == "EXP":
            dados_exp.append(json_serie_page['x']['data'][item])

        if (ano == ano_anterior or ano == ano_atual) and tipo == "IMP":
            dados_imp.append(json_serie_page['x']['data'][item])

    serie_imp = []
    serie_exp = []

    for row in dados_imp:
        if(row['PERIODO'] == 'Total'):
            mes = pd.to_datetime(row['PERIODO2'], format='%Y/%m/%d', errors='coerce')
            mes = mes.strftime("%Y-%m-%dT%H:%M:%SZ")
            fob = '{:,.0f}'.format(row['VL_FOB']).replace(",",".")
            fob = fob +',00'
            serie_imp.append({'x': mes, 'y': fob})
  
    for row in dados_exp:
        if(row['PERIODO'] == 'Total'):
            mes = pd.to_datetime(row['PERIODO2'], format='%Y/%m/%d', errors='coerce')
            mes = mes.strftime("%Y-%m-%dT%H:%M:%SZ")
            fob = '{:,.0f}'.format(row['VL_FOB']).replace(",",".")
            fob = fob +',00'
            serie_exp.append({'x': mes, 'y': fob})

    comex_dict = {
        'importacoes_porcentagem': importacoes_porcentagem,
        'importacoes_referencia': importacoes_referencia,
        'exportacoes_porcentagem': exportacoes_porcentagem,
        'exportacoes_referencia': exportacoes_referencia,
        'serie_imp': serie_imp,
        'serie_exp': serie_exp,
    }

    return comex_dict

def mComex():

    brasil = cath_dados(1, 0, '#série-histórica')
    goias = cath_dados(5, 8, '#goiás-série-histórica')
    persistir = PIndicadores(get_db_connection_string())

    ###Ultimo dado
    data_hora_formatada = datetime.strptime(brasil['serie_imp'][-1]['x'], "%Y-%m-%dT%H:%M:%SZ")
    data_formatada = data_hora_formatada.strftime("%Y-%m-%d")
    data= persistir.ultimaData(Indice.importacoes.value, Regiao.brasil.value)
    if(data == None):
        dataBanco = data_formatada
    else:
        dataBanco = data.strftime("%Y-%m-%d")

    if(dataBanco != data_formatada or data == None):
        persistir.inserir(
        date=data_formatada,
        valor=brasil['serie_imp'][-1]['y'],
        regiao=Regiao.brasil.value,
        tipo=Indice.importacoes.value, 
        )
        persistir.inserir(
            date=data_formatada,
            valor=brasil['serie_exp'][-1]['y'],
            regiao=Regiao.brasil.value,
            tipo=Indice.exportacoes.value, 
        )
        print("Dados para o Brasil inseridos")
    else:
        print("Valor ja Existente")


    print("-----")
    data_hora_formatada = datetime.strptime(goias['serie_imp'][-1]['x'], "%Y-%m-%dT%H:%M:%SZ")
    data_formatada = data_hora_formatada.strftime("%Y-%m-%d")
    data = persistir.ultimaData(Indice.exportacoes.value, Regiao.goias.value)
    if(data == None):

        dataBanco = data_formatada
    else:
        dataBanco = data.strftime("%Y-%m-%d")

    if(dataBanco != data_formatada or data == None):
        persistir.inserir(
            date=data_formatada,
            valor=goias['serie_imp'][-1]['y'],
            regiao=Regiao.goias.value,
            tipo=Indice.importacoes.value, 
        )
        persistir.inserir(
            date=data_formatada,
            valor=goias['serie_exp'][-1]['y'],
            regiao=Regiao.goias.value,
            tipo=Indice.exportacoes.value, 
        )
        print("Dados para Goiás inseridos!")
    else:
        print("Comex ja existente")



##Está desativado no momento por erro da api de fornecimento de dados