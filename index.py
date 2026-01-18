import pandas as pd
import sqlite3

# 1. Extract (Extração)
df = pd.read_csv('desafio_clientes.csv', sep=';')

# 2. Transform (Transformação)
df = df.drop_duplicates().dropna()

# Padronizar nomes para maiúsculas
df['Nome'] = df['Nome'].str.upper()

# Remover espaços extras nos emails
df['Email'] = df['Email'].str.strip()

# Criar coluna de faixa etária
df['Faixa_Etaria'] = df['Idade'].apply(lambda x: 'Jovem' if x < 30 else 'Adulto')

# Converter Data_Cadastro para datetime
df['Data_Cadastro'] = pd.to_datetime(df['Data_Cadastro'])

print("Dados transformados:")
print(df.head())

# 3. Load (Carregamento no SQLite)
# Criar conexão com banco SQLite (arquivo clientes.db)
conn = sqlite3.connect('clientes.db')
cursor = conn.cursor()

# Criar tabela com ID auto increment
cursor.execute("""
CREATE TABLE IF NOT EXISTS clientes (
    ID INTEGER PRIMARY KEY AUTOINCREMENT,
    Nome TEXT NOT NULL,
    Email TEXT UNIQUE NOT NULL,
    Telefone TEXT,
    Idade INTEGER,
    Cidade TEXT,
    Estado TEXT,
    Data_Cadastro DATE,
    Status TEXT,
    Faixa_Etaria TEXT
);
""")

# Remover coluna ID do DataFrame para deixar o banco gerar automaticamente
if 'ID' in df.columns:
    df = df.drop(columns=['ID'])

# Buscar emails já existentes no banco
cursor.execute("SELECT Email FROM clientes")
emails_existentes = {row[0] for row in cursor.fetchall()}

# Filtrar apenas os novos clientes
df_novos = df[~df['Email'].isin(emails_existentes)]

# Inserir apenas os novos registros
df_novos.to_sql('clientes', conn, if_exists='append', index=False)

# Confirmar inserção
cursor.execute("SELECT * FROM clientes;")
rows = cursor.fetchall()
print("\nDados no banco:")
for row in rows:
    print(row)

# Fechar conexão
conn.commit()
conn.close()