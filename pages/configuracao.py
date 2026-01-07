import streamlit as st
import json
import os
from src.database import DatabaseHandler

st.set_page_config(page_title="Configuração do Experimento", layout="wide")
st.title("⚙️ Criar Nova Configuração de Análise")

# Inicializa Banco
db = DatabaseHandler()

# Garante que a pasta configs existe
if not os.path.exists('configs'):
    os.makedirs('configs')

with st.form("config_form"):
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("1. Seleção de Dados")
        # Busca opções dinâmicas do banco
        sensores_disp = db.get_available_sensors()
        falhas_disp = db.get_available_faults()
        
        selected_sensors = st.multiselect("Sensores Alvo", options=sensores_disp, default=sensores_disp[:1])
        selected_faults = st.multiselect("Tipos de Falha", options=falhas_disp, default=['normal', 'estatico'])
        selected_severity = st.multiselect("Severidade", options=['n1', 'n2', 'n3', 'NA'], default=['n1', 'n2', 'n3', 'NA'])
    
    with col2:
        st.subheader("2. Algoritmo & Hiperparâmetros")
        model_type = st.selectbox("Modelo", ["Random Forest", "SVM", "K-Means (Não Supervisionado)", "KNN"])
        
        # Parâmetros dinâmicos baseados no modelo
        params = {}
        if model_type == "Random Forest":
            params['n_estimators'] = st.number_input("Nº Árvores", 10, 500, 100)
            params['max_depth'] = st.number_input("Profundidade Máx", 2, 50, 10)
        elif model_type == "K-Means (Não Supervisionado)":
            params['n_clusters'] = st.number_input("Nº Clusters", 2, 10, 4)
            
        st.subheader("3. Pré-processamento")
        use_fft = st.checkbox("Aplicar FFT (Domínio da Frequência)", value=True)
        normalize = st.checkbox("Normalizar Dados (StandardScaler)", value=True)

    # Nome do Arquivo
    st.divider()
    config_name = st.text_input("Nome da Configuração (sem .json)", "experimento_vibracao_v1")
    
    # Botão de Salvar
    submitted = st.form_submit_button("💾 Salvar Configuração JSON")
    
    if submitted:
        if not selected_sensors or not selected_faults:
            st.error("Selecione pelo menos um sensor e uma falha.")
        else:
            # Estrutura do JSON
            config_data = {
                "metadata": {
                    "name": config_name,
                    "description": f"Analise usando {model_type} em {selected_sensors}"
                },
                "data_filter": {
                    "sensors": selected_sensors,
                    "faults": selected_faults,
                    "severities": selected_severity
                },
                "model": {
                    "type": model_type,
                    "params": params
                },
                "preprocessing": {
                    "apply_fft": use_fft,
                    "normalize": normalize
                }
            }
            
            # Salvar no disco
            file_path = os.path.join("configs", f"{config_name}.json")
            with open(file_path, 'w') as f:
                json.dump(config_data, f, indent=4)
            
            st.success(f"Configuração salva com sucesso em: {file_path}")
            
            # Preview da quantidade de dados
            qtd = db.get_data_count_by_config(selected_sensors, selected_faults, selected_severity)
            st.info(f"🔍 Essa configuração irá processar aproximadamente **{qtd} janelas** de dados.")
