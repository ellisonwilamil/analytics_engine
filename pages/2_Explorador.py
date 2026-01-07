# import streamlit as st
# import pandas as pd
# import plotly.graph_objs as go
# from src.data_loader import DataLoader

# st.set_page_config(page_title="Explorador de Sinais", layout="wide")
# loader = DataLoader()

# st.title("🔬 Explorador Visual de Sinais (Bancada Virtual)")

# # --- COLUNA LATERAL: SELEÇÃO DOS DADOS ---
# with st.sidebar:
#     st.header("1. Sinal Principal (Azul)")
    
#     # Hierarquia de Seleção
#     sensor_1 = st.selectbox("Sensor", loader.get_sensors(), key='s1')
#     falhas_disp_1 = loader.get_faults(sensor_1)
#     falha_1 = st.selectbox("Tipo de Falha", falhas_disp_1, key='f1')
    
#     # Busca arquivos disponíveis
#     df_files_1 = loader.get_files(sensor_1, falha_1)
#     if df_files_1.empty:
#         st.error("Sem arquivos.")
#         st.stop()
        
#     # Cria um label amigável para o dropdown (ex: "estatico_n1.csv (ID: 50)")
#     file_map_1 = {f"{row['nome_arquivo_origem']} ({row['severidade']})": row['id'] for _, row in df_files_1.iterrows()}
#     file_label_1 = st.selectbox("Arquivo de Origem", list(file_map_1.keys()), key='file1')
#     catalog_id_1 = file_map_1[file_label_1]
    
#     # Seleciona Janela
#     windows_1 = loader.get_windows(catalog_id_1)
#     win_num_1 = st.selectbox("Janela Temporal (4s)", windows_1, key='w1')

#     st.markdown("---")
    
#     # --- COMPARAÇÃO (OPCIONAL) ---
#     st.header("2. Sinal de Comparação (Vermelho)")
#     enable_comp = st.checkbox("Habilitar Comparação")
    
#     sinal_2 = None
#     label_2 = ""
    
#     if enable_comp:
#         sensor_2 = st.selectbox("Sensor", loader.get_sensors(), key='s2', index=0)
#         falha_2 = st.selectbox("Tipo de Falha", loader.get_faults(sensor_2), key='f2')
        
#         df_files_2 = loader.get_files(sensor_2, falha_2)
#         if not df_files_2.empty:
#             file_map_2 = {f"{row['nome_arquivo_origem']} ({row['severidade']})": row['id'] for _, row in df_files_2.iterrows()}
#             file_label_2 = st.selectbox("Arquivo", list(file_map_2.keys()), key='file2')
#             catalog_id_2 = file_map_2[file_label_2]
            
#             windows_2 = loader.get_windows(catalog_id_2)
#             # Tenta pegar o mesmo número de janela para ser justo
#             default_ix = windows_2.index(win_num_1) if win_num_1 in windows_2 else 0
#             win_num_2 = st.selectbox("Janela", windows_2, index=default_ix, key='w2')
            
#             # Busca Dados 2
#             sinal_2 = loader.get_signal_data(catalog_id_2, win_num_2)
#             label_2 = f"{falha_2} ({file_label_2})"

# # --- BUSCA DADOS PRINCIPAIS ---
# sinal_1 = loader.get_signal_data(catalog_id_1, win_num_1)

# if sinal_1 is None:
#     st.error("Erro ao carregar sinal.")
#     st.stop()

# # --- ÁREA DE PLOTAGEM ---

# # 1. Gráfico no Domínio do Tempo
# st.subheader("📈 Domínio do Tempo (Waveform)")
# st.caption("Use o mouse para dar zoom em regiões específicas e ver a deformação da onda.")

# fig_time = go.Figure()
# # Adiciona Sinal 1
# fig_time.add_trace(go.Scatter(y=sinal_1, mode='lines', name=f"{falha_1} (Principal)", line=dict(color='blue', width=1)))

# # Adiciona Sinal 2 (se houver)
# if enable_comp and sinal_2 is not None:
#     fig_time.add_trace(go.Scatter(y=sinal_2, mode='lines', name=f"{falha_2} (Comparação)", line=dict(color='red', width=1, dash='dot')))

# fig_time.update_layout(height=400, margin=dict(l=0, r=0, t=30, b=0), xaxis_title="Amostras (n)", yaxis_title="Amplitude")
# st.plotly_chart(fig_time, use_container_width=True)


# # 2. Gráfico no Domínio da Frequência (FFT)
# st.subheader("📊 Domínio da Frequência (Espectro)")
# st.caption("Aqui você identifica os picos de falha (harmônicos).")

# freq_x1, amp_y1 = loader.compute_fft(sinal_1)

# fig_freq = go.Figure()
# fig_freq.add_trace(go.Scatter(x=freq_x1, y=amp_y1, name="Espectro Principal", line=dict(color='blue')))

# if enable_comp and sinal_2 is not None:
#     freq_x2, amp_y2 = loader.compute_fft(sinal_2)
#     # CORREÇÃO AQUI: opacity=0.7 fica fora do line=dict(...)
#     fig_freq.add_trace(go.Scatter(
#         x=freq_x2, 
#         y=amp_y2, 
#         name="Espectro Comparação", 
#         opacity=0.7, 
#         line=dict(color='red')
#     ))

# # Configura o X para focar nas frequências baixas (onde as falhas mecânicas aparecem, ex: 0 a 200Hz)
# fig_freq.update_layout(
#     height=400, 
#     xaxis_range=[0, 400], # Foca no início do espectro (ajustável no zoom)
#     margin=dict(l=0, r=0, t=30, b=0), 
#     xaxis_title="Frequência (Hz)", 
#     yaxis_title="Magnitude"
# )
# st.plotly_chart(fig_freq, use_container_width=True)

# st.info("💡 Dica: Dê zoom na região de 30Hz a 100Hz no gráfico de Frequência para comparar os picos.")

import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objs as go
import io
import scipy.io.wavfile as wav
from src.data_loader import DataLoader

st.set_page_config(page_title="Explorador de Sinais", layout="wide")
loader = DataLoader()

# --- FUNÇÃO AUXILIAR PARA ÁUDIO ---
def generate_audio_bytes(signal, fs=20000):
    """
    Converte o array de vibração em bytes de áudio WAV.
    Normaliza o sinal entre -1.0 e 1.0 para evitar distorção (clipping).
    """
    # Normalização (Segurança para os ouvidos)
    max_val = np.max(np.abs(signal))
    if max_val > 0:
        norm_signal = signal / max_val
    else:
        norm_signal = signal
        
    # Cria arquivo na memória RAM
    virtual_file = io.BytesIO()
    # Salva como WAV (float32)
    wav.write(virtual_file, fs, norm_signal.astype(np.float32))
    return virtual_file

# ----------------------------------

st.title("🔬 Explorador Visual de Sinais (Bancada Virtual)")

# --- COLUNA LATERAL: SELEÇÃO DOS DADOS ---
with st.sidebar:
    st.header("1. Sinal Principal (Azul)")
    
    sensor_1 = st.selectbox("Sensor", loader.get_sensors(), key='s1')
    falhas_disp_1 = loader.get_faults(sensor_1)
    falha_1 = st.selectbox("Tipo de Falha", falhas_disp_1, key='f1')
    
    # Busca arquivos disponíveis
    df_files_1 = loader.get_files(sensor_1, falha_1)
    if df_files_1.empty:
        st.error("Sem arquivos.")
        st.stop()
        
    file_map_1 = {f"{row['nome_arquivo_origem']} ({row['severidade']})": row['id'] for _, row in df_files_1.iterrows()}
    file_label_1 = st.selectbox("Arquivo de Origem", list(file_map_1.keys()), key='file1')
    catalog_id_1 = file_map_1[file_label_1]
    
    # Seleciona Janela
    windows_1 = loader.get_windows(catalog_id_1)
    win_num_1 = st.selectbox("Janela Temporal (4s)", windows_1, key='w1')

    st.markdown("---")
    
    # --- COMPARAÇÃO ---
    st.header("2. Sinal de Comparação (Vermelho)")
    enable_comp = st.checkbox("Habilitar Comparação")
    
    sinal_2 = None
    sensor_2 = None # Inicializa variável
    
    if enable_comp:
        sensor_2 = st.selectbox("Sensor", loader.get_sensors(), key='s2', index=0)
        falha_2 = st.selectbox("Tipo de Falha", loader.get_faults(sensor_2), key='f2')
        
        df_files_2 = loader.get_files(sensor_2, falha_2)
        if not df_files_2.empty:
            file_map_2 = {f"{row['nome_arquivo_origem']} ({row['severidade']})": row['id'] for _, row in df_files_2.iterrows()}
            file_label_2 = st.selectbox("Arquivo", list(file_map_2.keys()), key='file2')
            catalog_id_2 = file_map_2[file_label_2]
            
            windows_2 = loader.get_windows(catalog_id_2)
            default_ix = windows_2.index(win_num_1) if win_num_1 in windows_2 else 0
            win_num_2 = st.selectbox("Janela", windows_2, index=default_ix, key='w2')
            
            sinal_2 = loader.get_signal_data(catalog_id_2, win_num_2)

# --- BUSCA DADOS PRINCIPAIS ---
sinal_1 = loader.get_signal_data(catalog_id_1, win_num_1)

if sinal_1 is None:
    st.error("Erro ao carregar sinal.")
    st.stop()

# --- ÁREA DE PLOTAGEM ---

# 1. Gráfico no Domínio do Tempo
st.subheader("📈 Domínio do Tempo (Waveform)")
fig_time = go.Figure()
fig_time.add_trace(go.Scatter(y=sinal_1, mode='lines', name=f"{falha_1} (Principal)", line=dict(color='blue', width=1)))

if enable_comp and sinal_2 is not None:
    fig_time.add_trace(go.Scatter(y=sinal_2, mode='lines', name=f"{falha_2} (Comp.)", line=dict(color='red', width=1, dash='dot')))

fig_time.update_layout(height=350, margin=dict(l=0, r=0, t=30, b=0), xaxis_title="Amostras (n)", yaxis_title="Amplitude")
st.plotly_chart(fig_time, use_container_width=True)

# --- PLAYER DE ÁUDIO (SONIFICAÇÃO) ---
# Cria colunas para os players ficarem lado a lado se houver comparação
col_audio1, col_audio2 = st.columns(2)

with col_audio1:
    # Só mostra áudio se for sensor AUG (vibração)
    if "AUG" in sensor_1:
        st.markdown(f"🔊 **Ouvir Vibração Principal** ({sensor_1})")
        audio_bytes_1 = generate_audio_bytes(sinal_1)
        st.audio(audio_bytes_1, format="audio/wav")

with col_audio2:
    if enable_comp and sinal_2 is not None and sensor_2 is not None:
        if "AUG" in sensor_2:
            st.markdown(f"🔊 **Ouvir Vibração Comparação** ({sensor_2})")
            audio_bytes_2 = generate_audio_bytes(sinal_2)
            st.audio(audio_bytes_2, format="audio/wav")

st.divider()

# 2. Gráfico no Domínio da Frequência
st.subheader("📊 Domínio da Frequência (Espectro)")
freq_x1, amp_y1 = loader.compute_fft(sinal_1)

fig_freq = go.Figure()
fig_freq.add_trace(go.Scatter(x=freq_x1, y=amp_y1, name="Espectro Principal", line=dict(color='blue')))

if enable_comp and sinal_2 is not None:
    freq_x2, amp_y2 = loader.compute_fft(sinal_2)
    fig_freq.add_trace(go.Scatter(
        x=freq_x2, 
        y=amp_y2, 
        name="Espectro Comparação", 
        opacity=0.7, 
        line=dict(color='red')
    ))

fig_freq.update_layout(
    height=350, 
    xaxis_range=[0, 400], 
    margin=dict(l=0, r=0, t=30, b=0), 
    xaxis_title="Frequência (Hz)", 
    yaxis_title="Magnitude"
)
st.plotly_chart(fig_freq, use_container_width=True)