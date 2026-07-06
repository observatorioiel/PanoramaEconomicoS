import os
from dotenv import load_dotenv

# Carrega as variáveis de ambiente do arquivo .env (se existir)
load_dotenv()

def get_db_connection_string():
    """
    Monta a string de conexão do PostgreSQL a partir de variáveis de ambiente.
    Configure essas variáveis no arquivo .env (veja .env.example).
    """
    conexao = os.getenv("DATABASE_URL")
    if conexao:
        return conexao

    # Alternativa: montar a partir de variáveis separadas
    user = os.getenv("DB_USER", "postgres")
    password = os.getenv("DB_PASSWORD", "")
    host = os.getenv("DB_HOST", "localhost")
    port = os.getenv("DB_PORT", "5432")
    database = os.getenv("DB_NAME", "panoramaEconomico")

    if not password:
        raise RuntimeError(
            "Variáveis de conexão com o banco não encontradas. "
            "Crie um arquivo .env baseado em .env.example."
        )

    return f"postgresql://{user}:{password}@{host}:{port}/{database}"
