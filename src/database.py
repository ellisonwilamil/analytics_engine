# import os
# import pandas as pd
# import streamlit as st
# from sqlalchemy import create_engine, text
# from dotenv import load_dotenv

# # Carrega variáveis de ambiente
# load_dotenv()

# class DatabaseHandler:
#     def __init__(self):
#         self.connection_str = f"postgresql+psycopg2://{os.getenv('DB_USER')}:{os.getenv('DB_PASS')}@{os.getenv('DB_HOST')}:{os.getenv('DB_PORT')}/{os.getenv('DB_NAME')}"
#         self.engine = self._get_engine()

#     @st.cache_resource
#     def _get_engine(_self):
#         """Cria engine com cache para evitar reconexões desnecessárias."""
#         return create_engine(_self.connection_str)

#     def get_available_sensors(self):
#         """Retorna lista única de sensores disponíveis."""
#         query = "SELECT DISTINCT sensor FROM catalogo_arquivos ORDER BY sensor;"
#         try:
#             df = pd.read_sql(query, self.engine)
#             return df['sensor'].tolist()
#         except Exception as e:
#             st.error(f"Erro ao buscar sensores: {e}")
#             return []

#     def get_available_faults(self):
#         """Retorna lista de tipos de falhas."""
#         query = "SELECT DISTINCT tipo_falha FROM catalogo_arquivos ORDER BY tipo_falha;"
#         df = pd.read_sql(query, self.engine)
#         return df['tipo_falha'].tolist()

#     def get_data_count_by_config(self, sensores, falhas, severidades):
#         """
#         Retorna a contagem de janelas disponíveis para uma dada configuração.
#         Útil para o usuário saber se tem dados suficientes antes de treinar.
#         """
#         if not sensores or not falhas:
#             return 0
            
#         query = text("""
#             SELECT count(s.id) as total
#             FROM sinais_janelados s
#             JOIN catalogo_arquivos c ON s.catalogo_id = c.id
#             WHERE c.sensor IN :sensors
#             AND c.tipo_falha IN :faults
#             AND c.severidade IN :severities
#         """)
        
#         with self.engine.connect() as conn:
#             result = conn.execute(query, {
#                 "sensors": tuple(sensores),
#                 "faults": tuple(falhas),
#                 "severities": tuple(severidades)
#             }).fetchone()
#             return result[0]

#     def fetch_training_data(self, sensores, falhas, severidades, limit=None):
#         limit_clause = f"LIMIT {limit}" if limit else ""
        
#         # Lógica de Negócio: Normal não tem severidade (ou é 'NA')
#         # Separamos 'normal' do resto das falhas para tratar diferente na query
#         include_normal = 'normal' in falhas
        
#         # Lista de falhas que NÃO são normal (ex: estatico, dinamico)
#         faults_strict = [f for f in falhas if f != 'normal']
        
#         # Se a lista de severidades estiver vazia (usuário desmarcou tudo), 
#         # evitamos erro de SQL, mas mantemos a lógica
#         if not severidades:
#             severidades = ['__none__']

#         query = text(f"""
#             SELECT 
#                 c.sensor,
#                 c.tipo_falha,
#                 c.severidade,
#                 c.frequencia,
#                 s.dados_sinal,
#                 s.valor_rms,
#                 s.valor_maximo
#             FROM sinais_janelados s
#             JOIN catalogo_arquivos c ON s.catalogo_id = c.id
#             WHERE c.sensor IN :sensors
#             AND (
#                 -- Condição 1: Falhas reais respeitam o filtro de severidade
#                 (c.tipo_falha IN :strict_faults AND c.severidade IN :severities)
                
#                 OR
                
#                 -- Condição 2: Normal entra automático se foi selecionado (ignora severidade)
#                 (c.tipo_falha = 'normal' AND :include_normal = true)
#             )
#             {limit_clause}
#         """)
        
#         return pd.read_sql(query, self.engine, params={
#             "sensors": tuple(sensores),
#             "strict_faults": tuple(faults_strict),
#             "severities": tuple(severidades),
#             "include_normal": include_normal
#         })











# import os
# import pandas as pd
# from sqlalchemy import create_engine, text
# from dotenv import load_dotenv

# load_dotenv()

# class DatabaseHandler:
#     def __init__(self):
#         # Conexão via variáveis de ambiente
#         db_user = os.getenv('DB_USER')
#         db_pass = os.getenv('DB_PASS')
#         db_host = os.getenv('DB_HOST')
#         db_port = os.getenv('DB_PORT')
#         db_name = os.getenv('DB_NAME')
        
#         self.engine = create_engine(f"postgresql+psycopg2://{db_user}:{db_pass}@{db_host}:{db_port}/{db_name}")

#     def get_available_sensors(self):
#         return pd.read_sql("SELECT DISTINCT sensor FROM catalogo_arquivos ORDER BY sensor", self.engine)['sensor'].tolist()

#     def get_available_faults(self):
#         return pd.read_sql("SELECT DISTINCT tipo_falha FROM catalogo_arquivos ORDER BY tipo_falha", self.engine)['tipo_falha'].tolist()
        
#     def get_available_frequencies(self):
#         """NOVO: Retorna as rotações disponíveis (ex: 10, 20, 30 Hz)"""
#         # Ordena numericamente para ficar bonito no menu
#         return pd.read_sql("SELECT DISTINCT frequencia FROM catalogo_arquivos ORDER BY frequencia ASC", self.engine)['frequencia'].tolist()

#     def fetch_training_data(self, sensores, falhas, severidades, frequencias, limit=None):
#         """Atualizado para receber lista de frequências"""
#         limit_clause = f"LIMIT {limit}" if limit else ""
        
#         # Regra de Negócio: Normal não tem severidade
#         include_normal = 'normal' in falhas
#         faults_strict = [f for f in falhas if f != 'normal']
        
#         if not severidades:
#             severidades = ['__none__']
            
#         # Garante que frequencia seja uma tupla válida para o SQL
#         if not frequencias:
#              # Se não selecionou nada, não traz nada (segurança)
#              frequencias = [-1]

#         query = text(f"""
#             SELECT 
#                 c.sensor,
#                 c.tipo_falha,
#                 c.severidade,
#                 c.frequencia,
#                 s.dados_sinal,
#                 s.valor_rms,
#                 s.valor_maximo
#             FROM sinais_janelados s
#             JOIN catalogo_arquivos c ON s.catalogo_id = c.id
#             WHERE c.sensor IN :sensors
#             AND c.frequencia IN :frequencies  -- NOVO FILTRO
#             AND (
#                 -- Condição 1: Falhas (Respeita Severidade)
#                 (c.tipo_falha IN :strict_faults AND c.severidade IN :severities)
#                 OR
#                 -- Condição 2: Normal (Ignora Severidade)
#                 (c.tipo_falha = 'normal' AND :include_normal = true)
#             )
#             {limit_clause}
#         """)
        
#         return pd.read_sql(query, self.engine, params={
#             "sensors": tuple(sensores),
#             "strict_faults": tuple(faults_strict),
#             "severities": tuple(severidades),
#             "frequencies": tuple(frequencias), # Passa pro SQL
#             "include_normal": include_normal
#         })














import os
import pandas as pd
from sqlalchemy import create_engine, text
from dotenv import load_dotenv

load_dotenv()

class DatabaseHandler:
    def __init__(self):
        # Conexão via variáveis de ambiente
        db_user = os.getenv('DB_USER')
        db_pass = os.getenv('DB_PASS')
        db_host = os.getenv('DB_HOST')
        db_port = os.getenv('DB_PORT')
        db_name = os.getenv('DB_NAME')
        
        self.engine = create_engine(f"postgresql+psycopg2://{db_user}:{db_pass}@{db_host}:{db_port}/{db_name}")

    def get_available_sensors(self):
        return pd.read_sql("SELECT DISTINCT sensor FROM catalogo_arquivos ORDER BY sensor", self.engine)['sensor'].tolist()

    def get_available_faults(self):
        return pd.read_sql("SELECT DISTINCT tipo_falha FROM catalogo_arquivos ORDER BY tipo_falha", self.engine)['tipo_falha'].tolist()
        
    def get_available_frequencies(self):
        """
        Retorna apenas as frequências limpas: 5, 7.5, 10.
        """
        raw_list = pd.read_sql("SELECT DISTINCT frequencia FROM catalogo_arquivos", self.engine)['frequencia'].tolist()
        
        clean_set = set()
        
        for item in raw_list:
            s = str(item).strip()
            
            if not s or s.lower() == 'extra':
                continue
                
            # Limpeza visual para o usuário
            if '5' in s and '7' not in s: 
                clean_set.add('5')
            elif '7-5' in s or '7.5' in s:
                clean_set.add('7.5')
            elif '10' in s:
                clean_set.add('10')
                
        return sorted(list(clean_set), key=lambda x: float(x))

    def get_max_windows(self):
        return pd.read_sql("SELECT MAX(janela_numero) FROM sinais_janelados", self.engine).iloc[0,0]

    def fetch_training_data(self, sensores, falhas, severidades, frequencias, janela_range=(0, 1000), limit=None):
        limit_clause = f"LIMIT {limit}" if limit else ""
        
        include_normal = 'normal' in falhas
        faults_strict = [f for f in falhas if f != 'normal']
        
        if not severidades:
            severidades = ['__none__']

        # --- TRADUTOR DE FREQUÊNCIA (CORRIGIDO) ---
        db_frequencies = []
        if not frequencias:
             frequencias = [] 
             
        for f in frequencias:
            s_f = str(f)
            if s_f == '5':
                db_frequencies.append('5')
                db_frequencies.append('5\x1f') # Mantém este, que é o provável "quadrado"
                # A linha com \x00 foi removida pois trava o driver do banco
            elif s_f == '7.5':
                db_frequencies.append('7.5')
                db_frequencies.append('7-5')
            else:
                db_frequencies.append(s_f)
        
        if not db_frequencies:
            db_frequencies = ['-1'] 
        # -----------------------------

        j_min, j_max = janela_range

        query = text(f"""
            SELECT 
                c.sensor,
                c.tipo_falha,
                c.severidade,
                c.frequencia,
                s.janela_numero,
                s.dados_sinal,
                s.valor_rms,
                s.valor_maximo
            FROM sinais_janelados s
            JOIN catalogo_arquivos c ON s.catalogo_id = c.id
            WHERE c.sensor IN :sensors
            AND c.frequencia IN :frequencies 
            AND s.janela_numero BETWEEN :j_min AND :j_max
            AND (
                (c.tipo_falha IN :strict_faults AND c.severidade IN :severities)
                OR
                (c.tipo_falha = 'normal' AND :include_normal = true)
            )
            {limit_clause}
        """)
        
        return pd.read_sql(query, self.engine, params={
            "sensors": tuple(sensores),
            "strict_faults": tuple(faults_strict),
            "severities": tuple(severidades),
            "frequencies": tuple(db_frequencies),
            "j_min": j_min,
            "j_max": j_max,
            "include_normal": include_normal
        })