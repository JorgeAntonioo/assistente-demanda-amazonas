import os
import psycopg
from dotenv import load_dotenv

load_dotenv()

def conectar():
    conexao = psycopg.connect(
        host=os.getenv("DB_HOST"),
        dbname=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD")
    )
    
    return conexao

if __name__ == "__main__":
    conexao = conectar()
    print("Conexão realizada pelo database.py!")
    conexao.close()