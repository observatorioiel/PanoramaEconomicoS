from config import get_db_connection_string
from banco import PIndicadores
from indices import Indice
from regiao import Regiao

def pcomex(data, indice, brasil, goias):
    # Cria um objeto da classe PIndicadores e passa o indíce
    persistir = PIndicadores(get_db_connection_string())
    persistir.inserir(
        date=data,
        valor=brasil,
        regiao=1,
        tipo=indice, 
        )
    persistir.inserir(
        date=data,
        valor=goias,
        regiao=2,
        tipo=indice, 
        )
