import streamlit as st
import json
import os
import pandas as pd
from src.database import DatabaseHandler

st.set_page_config(page_title="Execução da Análise", layout="wide")
st.title("📊 Painel de Análise Comparativa")

db = DatabaseHandler()

# 1. Carregar Configurações Existentes
config_files = [f for f in os.listdir('configs') if f.endswith('.json')]

if not config_files:
    st.warning("Nenhuma configuração encontrada. Vá para a página 'Configuração' primeiro.")
    st.stop()

# Sidebar para Seleção
st.sidebar.header("Setup do Experimento")
selected_config_file = st.sidebar.selectbox("Carregar Configuração", config_files)

# Ler o JSON selecionado
with open(os.path.join('configs', selected_config_file), 'r') as f:
    config = json.load(f)

# Mostrar Resumo da Config
st.sidebar.info(f"**Modelo:** {config['model']['type']}")
st.sidebar.write("Sensores:", config['data_filter']['sensors'])

# --- ÁREA PRINCIPAL ---

st.subheader(f"Experimento: {config['metadata']['name']}")

# Botão para Rodar
if st.button("🚀 Executar Pipeline de Análise"):
    
    # 1. Extração de Dados (ETL)
    with st.status("Processando...", expanded=True) as status:
        st.write("🔌 Conectando ao Banco de Dados...")
        
        # Extrai filtros do JSON
        filtros = config['data_filter']
        
        # Busca Dados (Limitado a 1000 para teste inicial de performance)
        df = db.fetch_training_data(
            filtros['sensors'], 
            filtros['faults'], 
            filtros['severities'],
            limit=500 
        )
        
        if df.empty:
            status.update(label="Erro: Sem dados!", state="error")
            st.error("A query não retornou dados. Verifique os filtros no JSON.")
            st.stop()
            
        st.write(f"✅ Dados Carregados: {len(df)} amostras.")
        st.dataframe(df.head())
        
        st.write("🧠 Aplicando Pré-processamento (FFT)...")
        # (AQUI ENTRARÁ SUA FUNÇÃO DE FFT FUTURAMENTE)
        # Por enquanto, usamos valor_rms como feature 'dummy' para visualizar algo
        
        st.write(f"🤖 Treinando Modelo: {config['model']['type']}...")
        # (AQUI ENTRARÁ O SCIKIT-LEARN)
        
        status.update(label="Análise Concluída!", state="complete")
        
    # 2. Visualização de Resultados (Mockup para validar estrutura)
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Distribuição por Falha")
        st.bar_chart(df['tipo_falha'].value_counts())
        
    with col2:
        st.subheader("Comparativo RMS (Feature Simples)")
        # Gráfico simples para mostrar que temos dados
        st.scatter_chart(data=df, x='tipo_falha', y='valor_rms', color='sensor')

    st.success("Resultados gerados. Pronto para comparar com novas configurações.")
