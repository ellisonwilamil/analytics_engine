# import streamlit as st
# import pandas as pd
# import plotly.express as px
# import matplotlib.pyplot as plt
# import seaborn as sns
# from src.database import DatabaseHandler
# from src.ml_engine import MLEngine

# # Configuração da Página
# st.set_page_config(page_title="Dashboard TCC", layout="wide")

# # Inicializa o Backend (Conexão e Cérebro de ML)
# db = DatabaseHandler()
# ml = MLEngine()

# # --- BARRA LATERAL (CONTROLES) ---
# with st.sidebar:
#     st.header("🎛️ Controle do Experimento")
    
#     # 1. Seleção de Dados
#     st.subheader("1. Dados")
#     sensores_disp = db.get_available_sensors()
    
#     # Tenta selecionar AUG1 por padrão se existir, senão pega o primeiro
#     default_ix = sensores_disp.index('AUG1') if 'AUG1' in sensores_disp else 0
#     sensor = st.selectbox("Sensor", options=sensores_disp, index=default_ix)
    
#     falhas_disp = db.get_available_faults()
#     falhas = st.multiselect(
#         "Falhas para Analisar", 
#         options=falhas_disp, 
#         default=['normal', 'acoplado', 'estatico', 'quase_estatico']
#     )
    
#     severidades = st.multiselect(
#         "Severidades", 
#         options=['n1', 'n2', 'n3'], 
#         default=['n1', 'n2', 'n3']
#     )
    
#     # 2. Configuração do Modelo
#     st.divider()
#     st.subheader("2. Algoritmo (Baseline)")
#     modelo = st.selectbox(
#         "Modelo", 
#         ["DTC (Árvore de Decisão)", "SVM (Polinomial)", "OvO (One-vs-One)", "K-Means (Cluster)"]
#     )
    
#     params = {}
#     if modelo == "SVM (Polinomial)":
#         params['degree'] = st.slider("Grau do Polinômio", 2, 5, 3)
#     elif modelo == "K-Means (Cluster)":
#         params['n_clusters'] = st.slider("Número de Clusters", 2, 6, 3)
    
#     st.divider()
#     btn_executar = st.button("🔥 TREINAR E ANALISAR", type="primary", use_container_width=True)

# # --- ÁREA PRINCIPAL (RESULTADOS) ---
# st.title(f"📊 Análise: {sensor}")

# if btn_executar:
#     if not falhas:
#         st.error("Selecione pelo menos uma falha.")
#         st.stop()

#     # 1. Busca os Dados
#     with st.status("Processando...", expanded=True) as status:
#         st.write("🔌 Buscando dados no Banco SQL...")
#         # Busca até 3000 janelas para garantir performance na visualização
#         df = db.fetch_training_data([sensor], falhas, severidades, limit=3000)
        
#         if df.empty:
#             status.update(label="Sem dados!", state="error")
#             st.error("Nenhum dado encontrado com esses filtros.")
#             st.stop()
            
#         st.write(f"✅ Dados Carregados: {len(df)} janelas de 4 segundos.")
        
#         # 2. Executa a Lógica (Supervisionada ou Não)
#         st.write("🧠 Executando FFT e Treinamento...")
        
#         # Configuração para o ML Engine
#         config_mock = {
#             "model": {"type": modelo, "params": params},
#             "preprocessing": {"normalize": True}
#         }
        
#         if modelo == "K-Means (Cluster)":
#             # --- FLUXO DE CLUSTERIZAÇÃO ---
#             res = ml.run_clustering(df, config_mock)
#             status.update(label="Clusterização Concluída!", state="complete")
            
#             # Mostra Resultado Numérico
#             st.subheader("Resultados da Clusterização (Não Supervisionado)")
#             col1, col2 = st.columns([1, 3])
            
#             with col1:
#                 st.metric("Inércia (Qualidade)", f"{res['inertia']:.0f}")
#                 st.info(f"Clusters gerados: {params.get('n_clusters', 3)}")
            
#             with col2:
#                 # Prepara DataFrame de Plotagem
#                 df_plot = pd.DataFrame(res['X_pca'][:, :2], columns=['Componente 1', 'Componente 2'])
#                 df_plot['Cluster'] = res['labels'].astype(str)
                
#                 # --- CORREÇÃO DA LEGENDA AQUI ---
#                 # Trazemos as colunas originais para dentro do df_plot
#                 df_plot['tipo_falha'] = df['tipo_falha'].values
#                 df_plot['severidade'] = df['severidade'].values
                
#                 # Criamos uma coluna combinada: "Falha (Severidade)"
#                 df_plot['Legenda Real'] = df_plot.apply(
#                     lambda row: "Normal" if row['tipo_falha'] == 'normal' 
#                     else f"{row['tipo_falha']} ({row['severidade']})", 
#                     axis=1
#                 )
#                 # --------------------------------
                
#                 # Gráfico com Legenda Detalhada
#                 fig = px.scatter(
#                     df_plot, 
#                     x='Componente 1', 
#                     y='Componente 2', 
#                     color='Cluster',        # Cor = O que o robô achou
#                     symbol='Legenda Real',  # Formato = A verdade (Ex: Bolinha=Normal, Quadrado=n1)
#                     title="Clusters (Cores) vs Realidade (Formatos)",
#                     height=500,
#                     hover_data=['Legenda Real'] # Aparece ao passar o mouse
#                 )
                
#                 # Aumenta o tamanho dos pontos para facilitar leitura
#                 fig.update_traces(marker=dict(size=10, opacity=0.8))
#                 st.plotly_chart(fig, use_container_width=True)
                
#         else:
#             # --- FLUXO SUPERVISIONADO (Classificação) ---
#             res = ml.train_supervised(df, config_mock)
#             status.update(label="Treinamento Concluído!", state="complete")
            
#             # Mostra Resultado
#             st.divider()
            
#             # Métricas no topo
#             c1, c2, c3 = st.columns(3)
#             c1.metric("Acurácia Global", f"{res['accuracy']*100:.2f}%")
            
#             # Correção: Agora acessamos len(res['y_test']) com segurança
#             qtd_teste = len(res.get('y_test', []))
#             c2.metric("Amostras de Teste", qtd_teste)
            
#             c3.metric("Classes Identificadas", len(res['classes']))
            
#             # Abas para detalhes
#             tab1, tab2 = st.tabs(["Matriz de Confusão", "Relatório Detalhado"])
            
#             with tab1:
#                 # Matriz com Seaborn
#                 fig_cm, ax = plt.subplots(figsize=(8, 5))
#                 sns.heatmap(
#                     res['confusion_matrix'], 
#                     annot=True, 
#                     fmt='d', 
#                     cmap='Blues', 
#                     xticklabels=res['classes'], 
#                     yticklabels=res['classes']
#                 )
#                 plt.ylabel('Classe Real')
#                 plt.xlabel('Previsão do Modelo')
#                 plt.title("Matriz de Confusão")
#                 st.pyplot(fig_cm)
                
#             with tab2:
#                 st.write("Métricas detalhadas por classe:")
#                 st.json(res['report'])

# else:
#     # Tela inicial (esperando clique)
#     st.info("👈 Selecione os parâmetros na barra lateral e clique em TREINAR.")
#     st.markdown("""
#     ### Guia Rápido:
#     1.  **Replicar TCC:** Selecione `AUG1`, Modelo `DTC` e compare a acurácia.
#     2.  **Validar separação:** Use `K-Means` e veja se as bolinhas de falhas diferentes se separam no gráfico.
#     3.  **Comparar Sensores:** Teste a mesma falha com sensores diferentes (`AUG1` vs `IR`) para ver qual detecta melhor.
#     """)




















# import streamlit as st
# import pandas as pd
# import plotly.express as px
# import matplotlib.pyplot as plt
# import seaborn as sns
# from src.database import DatabaseHandler
# from src.ml_engine import MLEngine

# st.set_page_config(page_title="Dashboard TCC", layout="wide")

# db = DatabaseHandler()
# ml = MLEngine()

# # --- BARRA LATERAL ---
# with st.sidebar:
#     st.header("🎛️ Controle do Experimento")
    
#     st.subheader("1. Configuração da Bancada")
    
#     # A. SELEÇÃO DE SENSOR
#     sensores_disp = db.get_available_sensors()
#     default_ix = sensores_disp.index('AUG1') if 'AUG1' in sensores_disp else 0
#     sensor = st.selectbox("Sensor", options=sensores_disp, index=default_ix)
    
#     # B. SELEÇÃO DE ROTAÇÃO (NOVO)
#     freqs_disp = db.get_available_frequencies()
#     # Tenta selecionar 10Hz por padrão se existir (comum em experimentos)
#     freqs_selecionadas = st.multiselect(
#         "Rotação / Frequência (Hz)", 
#         options=freqs_disp,
#         default=freqs_disp # Por padrão seleciona tudo, mas usuário deve filtrar
#     )
#     if len(freqs_selecionadas) > 1:
#         st.caption("⚠️ Dica: Para clusters mais limpos, selecione apenas UMA frequência por vez.")

#     st.divider()
#     st.subheader("2. Seleção de Falhas")

#     # C. SELEÇÃO DE FALHAS
#     falhas_disp = db.get_available_faults()
#     falhas = st.multiselect(
#         "Tipos de Falha", 
#         options=falhas_disp, 
#         default=['normal', 'estatico']
#     )
    
#     # D. SELEÇÃO DE SEVERIDADES
#     # Apenas aparece se houver falhas selecionadas (além do normal)
#     severidades = st.multiselect(
#         "Severidades (apenas p/ falhas)", 
#         options=['n1', 'n2', 'n3'], 
#         default=['n1', 'n2', 'n3']
#     )
    
#     # Validação visual
#     tem_falha_anormal = any(f != 'normal' for f in falhas)
#     if tem_falha_anormal and not severidades:
#         st.error("⚠️ Falha selecionada sem severidade!")

#     st.divider()
#     st.subheader("3. Algoritmo (Baseline)")
#     modelo = st.selectbox(
#         "Modelo", 
#         ["K-Means (Cluster)", "DTC (Árvore de Decisão)", "SVM (Polinomial)", "OvO (One-vs-One)"]
#     )
    
#     params = {}
#     if modelo == "SVM (Polinomial)":
#         params['degree'] = st.slider("Grau do Polinômio", 2, 5, 3)
#     elif modelo == "K-Means (Cluster)":
#         params['n_clusters'] = st.slider("Número de Clusters", 2, 6, 3)
    
#     st.divider()
#     btn_executar = st.button("🔥 PROCESSAR DADOS", type="primary", use_container_width=True)

# # --- CORPO PRINCIPAL ---
# st.title(f"📊 Análise: {sensor}")

# if btn_executar:
#     if not falhas:
#         st.error("Selecione pelo menos uma condição (Normal ou Falha).")
#         st.stop()
#     if not freqs_selecionadas:
#         st.error("Selecione a frequência de rotação.")
#         st.stop()

#     # 1. Busca os Dados (passando agora as frequências)
#     with st.status("Carregando dataset...", expanded=True) as status:
#         st.write("🔌 Consultando banco de dados...")
        
#         df = db.fetch_training_data(
#             [sensor], 
#             falhas, 
#             severidades, 
#             freqs_selecionadas, # Passando o novo filtro
#             limit=3000
#         )
        
#         if df.empty:
#             status.update(label="Dataset vazio!", state="error")
#             st.error("Nenhum dado encontrado para essa combinação de filtros.")
#             st.stop()
            
#         st.write(f"✅ Dados Carregados: {len(df)} janelas.")
#         st.write("🧠 Executando pipeline de ML...")
        
#         config_mock = {
#             "model": {"type": modelo, "params": params},
#             "preprocessing": {"normalize": True}
#         }
        
#         if modelo == "K-Means (Cluster)":
#             # --- CLUSTERIZAÇÃO ---
#             res = ml.run_clustering(df, config_mock)
#             status.update(label="Concluído!", state="complete")
            
#             st.subheader("Clusterização Não Supervisionada")
#             col1, col2 = st.columns([1, 3])
            
#             with col1:
#                 st.metric("Inércia", f"{res['inertia']:.0f}")
#                 st.info(f"O algoritmo tentou separar os dados em {params.get('n_clusters', 3)} grupos.")
            
#             with col2:
#                 # Prepara Plot
#                 df_plot = pd.DataFrame(res['X_pca'][:, :2], columns=['C1', 'C2'])
#                 df_plot['Cluster'] = res['labels'].astype(str)
#                 df_plot['tipo_falha'] = df['tipo_falha'].values
#                 df_plot['severidade'] = df['severidade'].values
                
#                 # Legenda Inteligente (Normal vs Falha)
#                 df_plot['Legenda'] = df_plot.apply(
#                     lambda row: "Normal" if row['tipo_falha'] == 'normal' 
#                     else f"{row['tipo_falha']} ({row['severidade']})", 
#                     axis=1
#                 )
                
#                 fig = px.scatter(
#                     df_plot, x='C1', y='C2', 
#                     color='Cluster', symbol='Legenda',
#                     title=f"Clusters K-Means ({', '.join(map(str, freqs_selecionadas))} Hz)",
#                     height=500
#                 )
#                 fig.update_traces(marker=dict(size=10, opacity=0.8))
#                 st.plotly_chart(fig, use_container_width=True)
                
#         else:
#             # --- SUPERVISIONADO ---
#             res = ml.train_supervised(df, config_mock)
#             status.update(label="Treinamento Concluído!", state="complete")
            
#             st.divider()
#             c1, c2, c3 = st.columns(3)
#             c1.metric("Acurácia", f"{res['accuracy']*100:.2f}%")
#             c2.metric("Amostras Teste", len(res.get('y_test', [])))
#             c3.metric("Classes", len(res['classes']))
            
#             tab1, tab2 = st.tabs(["Matriz de Confusão", "Detalhes"])
#             with tab1:
#                 fig_cm, ax = plt.subplots(figsize=(6, 4))
#                 sns.heatmap(res['confusion_matrix'], annot=True, fmt='d', cmap='Blues', 
#                             xticklabels=res['classes'], yticklabels=res['classes'])
#                 plt.xlabel('Previsão')
#                 plt.ylabel('Real')
#                 st.pyplot(fig_cm)
#             with tab2:
#                 st.json(res['report'])






import streamlit as st
import pandas as pd
import plotly.express as px
import matplotlib.pyplot as plt
import seaborn as sns
from src.database import DatabaseHandler
from src.ml_engine import MLEngine

st.set_page_config(page_title="Dashboard TCC", layout="wide")

db = DatabaseHandler()
ml = MLEngine()

# --- BARRA LATERAL ---
with st.sidebar:
    st.header("🎛️ Controle do Experimento")
    
    st.subheader("1. Configuração da Bancada")
    
    # SENSOR
    sensores_disp = db.get_available_sensors()
    default_ix = sensores_disp.index('AUG1') if 'AUG1' in sensores_disp else 0
    sensor = st.selectbox("Sensor", options=sensores_disp, index=default_ix)
    
    # ROTAÇÃO
    freqs_disp = db.get_available_frequencies()
    freqs_selecionadas = st.multiselect(
        "Rotação / Frequência (Hz)", 
        options=freqs_disp,
        default=freqs_disp
    )

    # --- NOVO: SELEÇÃO DE JANELAS ---
    st.markdown("---")
    max_win = db.get_max_windows() or 100
    # Slider duplo: Permite selecionar um range (ex: 10 a 50) ou um ponto (5 a 5)
    janela_range = st.slider(
        "Intervalo de Janelas (Temporal)",
        min_value=0,
        max_value=int(max_win),
        value=(0, int(max_win)),
        help="Use para selecionar apenas janelas específicas (ex: regime permanente) ou uma única janela."
    )
    st.caption(f"Analisando janelas: {janela_range[0]} até {janela_range[1]}")
    # --------------------------------

    st.divider()
    st.subheader("2. Seleção de Falhas")

    falhas_disp = db.get_available_faults()
    falhas = st.multiselect(
        "Tipos de Falha", 
        options=falhas_disp, 
        default=['normal', 'estatico']
    )
    
    severidades = st.multiselect(
        "Severidades (apenas p/ falhas)", 
        options=['n1', 'n2', 'n3'], 
        default=['n1', 'n2', 'n3']
    )
    
    tem_falha_anormal = any(f != 'normal' for f in falhas)
    if tem_falha_anormal and not severidades:
        st.error("⚠️ Falha selecionada sem severidade!")

    st.divider()
    st.subheader("3. Algoritmo")
    modelo = st.selectbox(
        "Modelo", 
        ["K-Means (Cluster)", "DTC (Árvore de Decisão)", "SVM (Polinomial)", "OvO (One-vs-One)"]
    )
    
    params = {}
    if modelo == "SVM (Polinomial)":
        params['degree'] = st.slider("Grau do Polinômio", 2, 5, 3)
    elif modelo == "K-Means (Cluster)":
        params['n_clusters'] = st.slider("Número de Clusters", 2, 6, 3)
    
    st.divider()
    btn_executar = st.button("🔥 PROCESSAR DADOS", type="primary", use_container_width=True)

# --- CORPO PRINCIPAL ---
st.title(f"📊 Análise: {sensor}")

if btn_executar:
    if not falhas:
        st.error("Selecione pelo menos uma condição.")
        st.stop()
    if not freqs_selecionadas:
        st.error("Selecione a frequência.")
        st.stop()

    with st.status("Processando...", expanded=True) as status:
        st.write("🔌 Filtrando dados (Frequência + Janelas)...")
        
        # 1. Busca com o novo filtro de janelas
        df = db.fetch_training_data(
            [sensor], 
            falhas, 
            severidades, 
            freqs_selecionadas, 
            janela_range=janela_range, # Passa o range do slider
            limit=5000
        )
        
        if df.empty:
            status.update(label="Vazio!", state="error")
            st.error("Nenhum dado encontrado para essa janela/frequência.")
            st.stop()
            
        st.write(f"✅ Dados Carregados: {len(df)} amostras.")
        
        config_mock = {
            "model": {"type": modelo, "params": params},
            "preprocessing": {"normalize": True}
        }
        
        if modelo == "K-Means (Cluster)":
            # --- CLUSTERIZAÇÃO ---
            res = ml.run_clustering(df, config_mock)
            status.update(label="Concluído!", state="complete")
            
            st.subheader("Clusterização Não Supervisionada")
            col1, col2 = st.columns([1, 3])
            
            with col1:
                st.metric("Inércia", f"{res['inertia']:.0f}")
                st.info("Dica: Se as cores (Realidade) coincidirem com os Símbolos (Clusters), o modelo acertou.")
            
            with col2:
                df_plot = pd.DataFrame(res['X_pca'][:, :2], columns=['C1', 'C2'])
                # Cluster vira STRING para ser categórico, mas usaremos como Símbolo
                df_plot['Cluster ID'] = res['labels'].astype(str)
                df_plot['tipo_falha'] = df['tipo_falha'].values
                df_plot['severidade'] = df['severidade'].values
                
                # Legenda da Realidade (Normal, Estatico n1...)
                df_plot['Realidade'] = df_plot.apply(
                    lambda row: "Normal" if row['tipo_falha'] == 'normal' 
                    else f"{row['tipo_falha']} ({row['severidade']})", 
                    axis=1
                )
                
                # --- GRÁFICO CORRIGIDO (LEGENDA LIMPA) ---
                # COLOR = Realidade (Garante só 4 itens na legenda de cores)
                # SYMBOL = Cluster ID (Mostra geometricamente como o robô agrupou)
                fig = px.scatter(
                    df_plot, 
                    x='C1', y='C2', 
                    color='Realidade',      # Legenda Principal (O que nós sabemos)
                    symbol='Cluster ID',    # O que o Robô achou
                    title=f"K-Means: Cores (Real) vs Símbolos (Clusters) | Janelas {janela_range}",
                    height=500,
                    hover_data=['Cluster ID', 'Realidade']
                )
                
                fig.update_traces(marker=dict(size=12, opacity=0.8))
                st.plotly_chart(fig, use_container_width=True)
                
        else:
            # --- SUPERVISIONADO ---
            res = ml.train_supervised(df, config_mock)
            status.update(label="Treinamento Concluído!", state="complete")
            
            st.divider()
            c1, c2, c3 = st.columns(3)
            c1.metric("Acurácia", f"{res['accuracy']*100:.2f}%")
            c2.metric("Amostras", len(res.get('y_test', [])))
            c3.metric("Classes", len(res['classes']))
            
            tab1, tab2 = st.tabs(["Matriz de Confusão", "Detalhes"])
            with tab1:
                fig_cm, ax = plt.subplots(figsize=(6, 4))
                sns.heatmap(res['confusion_matrix'], annot=True, fmt='d', cmap='Blues', 
                            xticklabels=res['classes'], yticklabels=res['classes'])
                plt.xlabel('Previsão')
                plt.ylabel('Real')
                st.pyplot(fig_cm)
            with tab2:
                st.json(res['report'])