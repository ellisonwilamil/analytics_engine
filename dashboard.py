import streamlit as st
import pandas as pd
import plotly.express as px
import matplotlib.pyplot as plt
import seaborn as sns
from src.database import DatabaseHandler
from src.ml_engine import MLEngine

# Configuração da Página
st.set_page_config(page_title="Painel TCC", layout="wide")

# Inicializa o Backend (Conexão e Cérebro de ML)
db = DatabaseHandler()
ml = MLEngine()

# --- BARRA LATERAL (CONTROLES) ---
with st.sidebar:
    st.header("🎛️ Controle do Experimento")
    
    # 1. Seleção de Dados
    st.subheader("1. Dados")
    sensores_disp = db.get_available_sensors()
    # Tenta selecionar AUG1 por padrão se existir, senão pega o primeiro
    default_ix = sensores_disp.index('AUG1') if 'AUG1' in sensores_disp else 0
    sensor = st.selectbox("Sensor", options=sensores_disp, index=default_ix)
    
    falhas_disp = db.get_available_faults()
    falhas = st.multiselect("Falhas para Analisar", options=falhas_disp, default=['normal', 'estatico', 'quase_estatico'])
    
    severidades = st.multiselect("Severidades", options=['n1', 'n2', 'n3', 'NA'], default=['n1', 'n2', 'n3', 'NA'])
    
    # 2. Configuração do Modelo
    st.divider()
    st.subheader("2. Algoritmo (Baseline)")
    modelo = st.selectbox("Modelo", ["DTC (Árvore de Decisão)", "SVM (Polinomial)", "OvO (One-vs-One)", "K-Means (Cluster)"])
    
    params = {}
    if modelo == "SVM (Polinomial)":
        params['degree'] = st.slider("Grau do Polinômio", 2, 5, 3)
    elif modelo == "K-Means (Cluster)":
        params['n_clusters'] = st.slider("Número de Clusters", 2, 6, 3)
    
    st.divider()
    btn_executar = st.button("🔥 TREINAR E ANALISAR", type="primary", use_container_width=True)

# --- ÁREA PRINCIPAL (RESULTADOS) ---
st.title(f"📊 Análise: {sensor}")

if btn_executar:
    if not falhas:
        st.error("Selecione pelo menos uma falha.")
        st.stop()

    # 1. Busca os Dados
    with st.status("Processando...", expanded=True) as status:
        st.write("🔌 Buscando dados no Banco SQL...")
        df = db.fetch_training_data([sensor], falhas, severidades, limit=3000)
        
        if df.empty:
            status.update(label="Sem dados!", state="error")
            st.error("Nenhum dado encontrado com esses filtros.")
            st.stop()
            
        st.write(f"✅ Dados Carregados: {len(df)} janelas de 4 segundos.")
        
        # 2. Executa a Lógica (Supervisionada ou Não)
        st.write("🧠 Executando FFT e Treinamento...")
        
        # Configuração rápida formato JSON para o ML Engine
        config_mock = {
            "model": {"type": modelo, "params": params},
            "preprocessing": {"normalize": True}
        }
        
        if modelo == "K-Means (Cluster)":
            # FLUXO DE CLUSTERIZAÇÃO
            res = ml.run_clustering(df, config_mock)
            status.update(label="Clusterização Concluída!", state="complete")
            
            # Mostra Resultado
            st.subheader("Resultados da Clusterização")
            col1, col2 = st.columns([1, 3])
            with col1:
                st.metric("Inércia (Qualidade)", f"{res['inertia']:.0f}")
                st.info("Clusters gerados automaticamente baseados nas harmônicas.")
            
            with col2:
                # Gráfico de Dispersão (PCA Simulado com as 2 primeiras features da FFT)
                # O ML Engine retorna X_pca (que já é reduzido ou normalizado)
                # Vamos criar um DataFrame temporário para plotar
                df_plot = pd.DataFrame(res['X_pca'][:, :2], columns=['Componente 1', 'Componente 2'])
                df_plot['Cluster'] = res['labels'].astype(str)
                df_plot['Realidade'] = df['tipo_falha'].values # Para comparar visualmente
                
                fig = px.scatter(df_plot, x='Componente 1', y='Componente 2', color='Cluster', symbol='Realidade', 
                                 title="Agrupamento Identificado (K-Means)")
                st.plotly_chart(fig, use_container_width=True)
                
        else:
            # FLUXO SUPERVISIONADO (Classificação)
            res = ml.train_supervised(df, config_mock)
            status.update(label="Treinamento Concluído!", state="complete")
            
            # Mostra Resultado
            st.divider()
            
            # Métricas no topo
            c1, c2, c3 = st.columns(3)
            c1.metric("Acurácia", f"{res['accuracy']*100:.1f}%")
            c2.metric("Amostras de Teste", len(res['y_test']))
            c3.metric("Classes", len(res['classes']))
            
            # Abas para detalhes
            tab1, tab2 = st.tabs(["Matriz de Confusão", "Relatório Detalhado"])
            
            with tab1:
                # Matriz mais bonita com Plotly ou Seaborn
                fig_cm, ax = plt.subplots(figsize=(6, 4))
                sns.heatmap(res['confusion_matrix'], annot=True, fmt='d', cmap='Blues', 
                            xticklabels=res['classes'], yticklabels=res['classes'])
                plt.ylabel('Real')
                plt.xlabel('Previsto pelo Modelo')
                st.pyplot(fig_cm)
                
            with tab2:
                st.json(res['report'])

else:
    # Tela inicial (esperando clique)
    st.info("👈 Selecione os parâmetros na barra lateral e clique em TREINAR.")
    st.markdown("""
    **Como usar este painel para o TCC:**
    1.  **Para replicar o Baseline:** Selecione `AUG1` (Vibração) ou `IR` (Corrente), escolha `DTC` e clique em Treinar. Anote a acurácia.
    2.  **Para Clusterizar:** Mude o modelo para `K-Means`. Veja se ele consegue separar as falhas sozinho (sem saber os labels).
    3.  **Para Comparar:** Mude o sensor, treine de novo e veja se a acurácia sobe ou desce.
    """)