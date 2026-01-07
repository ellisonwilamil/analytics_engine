import os
import pandas as pd
import numpy as np
from sqlalchemy import create_engine, text
from scipy.fft import rfft, rfftfreq
from dotenv import load_dotenv

load_dotenv()

class DataLoader:
    def __init__(self):
        self.engine = create_engine(f"postgresql+psycopg2://{os.getenv('DB_USER')}:{os.getenv('DB_PASS')}@{os.getenv('DB_HOST')}:{os.getenv('DB_PORT')}/{os.getenv('DB_NAME')}")

    def get_sensors(self):
        return pd.read_sql("SELECT DISTINCT sensor FROM catalogo_arquivos ORDER BY sensor", self.engine)['sensor'].tolist()

    def get_faults(self, sensor):
        query = text("SELECT DISTINCT tipo_falha FROM catalogo_arquivos WHERE sensor = :s ORDER BY tipo_falha")
        return pd.read_sql(query, self.engine, params={"s": sensor})['tipo_falha'].tolist()

    def get_files(self, sensor, falha):
        """Lista os arquivos (experimentos) disponíveis para aquele sensor e falha"""
        query = text("""
            SELECT id, nome_arquivo_origem, severidade 
            FROM catalogo_arquivos 
            WHERE sensor = :s AND tipo_falha = :f 
            ORDER BY severidade, nome_arquivo_origem
        """)
        return pd.read_sql(query, self.engine, params={"s": sensor, "f": falha})

    def get_windows(self, catalogo_id):
        """Lista quantas janelas existem para um arquivo específico"""
        query = text("SELECT janela_numero FROM sinais_janelados WHERE catalogo_id = :cid ORDER BY janela_numero")
        return pd.read_sql(query, self.engine, params={"cid": catalogo_id})['janela_numero'].tolist()

    def get_signal_data(self, catalogo_id, janela_num):
        """Busca o sinal bruto (80.000 pontos) de uma janela específica"""
        query = text("""
            SELECT dados_sinal 
            FROM sinais_janelados 
            WHERE catalogo_id = :cid AND janela_numero = :jn
        """)
        df = pd.read_sql(query, self.engine, params={"cid": catalogo_id, "jn": janela_num})
        
        if not df.empty:
            sinal = np.array(df.iloc[0]['dados_sinal'])
            return sinal
        return None

    def compute_fft(self, sinal, fs=20000):
        """Calcula a FFT para visualização"""
        N = len(sinal)
        yf = rfft(sinal)
        xf = rfftfreq(N, 1 / fs)
        return xf, np.abs(yf)