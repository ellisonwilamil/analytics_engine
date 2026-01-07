import os
import pandas as pd
import streamlit as st
from sqlalchemy import create_engine, text
from dotenv import load_dotenv

# Carrega variáveis de ambiente
load_dotenv()

class DatabaseHandler:
    def __init__(self):
        self.connection_str = f"postgresql+psycopg2://{os.getenv('DB_USER')}:{os.getenv('DB_PASS')}@{os.getenv('DB_HOST')}:{os.getenv('DB_PORT')}/{os.getenv('DB_NAME')}"
        self.engine = self._get_engine()

    @st.cache_resource
    def _get_engine(_self):
        """Cria engine com cache para evitar reconexões desnecessárias."""
        return create_engine(_self.connection_str)

    def get_available_sensors(self):
        """Retorna lista única de sensores disponíveis."""
        query = "SELECT DISTINCT sensor FROM catalogo_arquivos ORDER BY sensor;"
        try:
            df = pd.read_sql(query, self.engine)
            return df['sensor'].tolist()
        except Exception as e:
            st.error(f"Erro ao buscar sensores: {e}")
            return []

    def get_available_faults(self):
        """Retorna lista de tipos de falhas."""
        query = "SELECT DISTINCT tipo_falha FROM catalogo_arquivos ORDER BY tipo_falha;"
        df = pd.read_sql(query, self.engine)
        return df['tipo_falha'].tolist()

    def get_data_count_by_config(self, sensores, falhas, severidades):
        """
        Retorna a contagem de janelas disponíveis para uma dada configuração.
        Útil para o usuário saber se tem dados suficientes antes de treinar.
        """
        if not sensores or not falhas:
            return 0
            
        query = text("""
            SELECT count(s.id) as total
            FROM sinais_janelados s
            JOIN catalogo_arquivos c ON s.catalogo_id = c.id
            WHERE c.sensor IN :sensors
            AND c.tipo_falha IN :faults
            AND c.severidade IN :severities
        """)
        
        with self.engine.connect() as conn:
            result = conn.execute(query, {
                "sensors": tuple(sensores),
                "faults": tuple(falhas),
                "severities": tuple(severidades)
            }).fetchone()
            return result[0]

    def fetch_training_data(self, sensores, falhas, severidades, limit=None):
        """
        Busca os dados BRUTOS (arrays) para o treinamento.
        CUIDADO: Isso pode ser pesado. O ideal é usar LIMIT.
        """
        limit_clause = f"LIMIT {limit}" if limit else ""
        
        query = text(f"""
            SELECT 
                c.sensor,
                c.tipo_falha,
                c.severidade,
                s.dados_sinal,
                s.valor_rms,
                s.valor_maximo
            FROM sinais_janelados s
            JOIN catalogo_arquivos c ON s.catalogo_id = c.id
            WHERE c.sensor IN :sensors
            AND c.tipo_falha IN :faults
            AND c.severidade IN :severities
            {limit_clause}
        """)
        
        # O Pandas converte automaticamente o Array do Postgres para lista Python
        return pd.read_sql(query, self.engine, params={
            "sensors": tuple(sensores),
            "faults": tuple(falhas),
            "severities": tuple(severidades)
        })
