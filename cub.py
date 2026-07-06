from config import get_db_connection_string
from banco import PIndicadores
from indices import Indice
from regiao import Regiao

def dadosCub(valor, mensal, anual, anualAcumulado, data):
    persistir = PIndicadores(get_db_connection_string())

    persistir.inserir(
        date=data,
        valor=valor,
        regiao=Regiao.goias.value,
        tipo=Indice.cub.value, 
        )
    persistir.inserir(
        date=data,
        valor=mensal,
        regiao=Regiao.goias.value,
        tipo=Indice.cub_variacao_mensal.value, 
        )
    persistir.inserir(
        date=data,
        valor=anual,
        regiao=Regiao.goias.value,
        tipo=Indice.cub_variacao_anual.value, 
        )
    persistir.inserir(
        date=data,
        valor=anualAcumulado,
        regiao=Regiao.goias.value,
        tipo=Indice.cub_variacao_anual_acumulado.value, 
        )
