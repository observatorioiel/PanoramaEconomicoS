from config import get_db_connection_string
from banco import PIndicadores
from indices import Indice
from regiao import Regiao

def saldoIndustria(valorBrasil, valorGoias, data):
    persistir = PIndicadores(get_db_connection_string())

    persistir.inserir(
        date=data,
        valor=valorBrasil,
        regiao=Regiao.brasil.value,
        tipo=Indice.saldo_de_empregados_da_ind_de_transformacao.value, 
        )
    persistir.inserir(
        date=data,
        valor=valorGoias,
        regiao=Regiao.goias.value,
        tipo=Indice.saldo_de_empregados_da_ind_de_transformacao.value, 
        )
    
    


