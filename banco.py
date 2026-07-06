import psycopg2
class PIndicadores:

    def __init__(self, conexao):
        # Estabelece uma conexão com o banco de dados PostgreSQL
        self.connection = psycopg2.connect(conexao)

    def inserir(self, date, valor, regiao, tipo):
        try:
            with self.connection.cursor() as cursor:
                # Executa um SQL para inserir dados na tabela 'indicadores'
                cursor.execute(
                    f"""
                    INSERT INTO public.indicadores(date, valor, ind_regiao, ind_indices)
                    values ('{date}', '{valor}', {regiao}, {tipo})
                """
                )
            # Comita a transação para salvar as alterações no banco de dados
            self.connection.commit()
            return True
        except psycopg2.Error as e:
            # Imprime a mensagem de erro se ocorrer uma exceção durante a inserção
            print(e)
            return False
        
    def ultimaData(self, fk_indice, regiao):
        try:
            with self.connection.cursor() as cursor:
                # Executa uma consulta SQL para recuperar a data máxima para um índice e região específicos
                cursor.execute(
                    f"""
                    SELECT MAX(date)
                    FROM public.indicadores
                    WHERE ind_indices = {fk_indice} and ind_regiao = {regiao}
                    """
                )
                # Recupera o resultado da consulta e retorna a data máxima
                ultima_data = cursor.fetchone()[0]
                return ultima_data
        except psycopg2.Error as e:
            # Imprime a mensagem de erro se ocorrer uma exceção durante a execução da consulta
            print(e)
            return None
