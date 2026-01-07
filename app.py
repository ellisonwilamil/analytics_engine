import streamlit as st

st.set_page_config(
    page_title="Home - TCC Bancada",
    page_icon="🏠",
    layout="wide"
)

# Título Principal
st.title("🔩 Sistema de Diagnóstico de Falhas em Motores")
st.subheader("Bancada Virtual e Ambiente de Análise Comparativa")

st.divider()

# Colunas para explicar os módulos
col1, col2 = st.columns(2)

with col1:
    st.info("### Módulo 1: Explorador de Sinais")
    st.markdown("""
    **Para que serve:**
    * 🔬 **Microscópio de Dados:** Visualize os sinais brutos.
    * 📈 **Domínio do Tempo:** Veja a forma de onda e distorções.
    * 📊 **Domínio da Frequência:** Identifique os harmônicos (picos) manualmente.
    
    👉 *Use esta aba para entender fisicamente o que acontece quando o motor falha.*
    """)

with col2:
    st.success("### Módulo 2: Dashboard ML (Baseline)")
    st.markdown("""
    **Para que serve:**
    * 🧠 **Inteligência Artificial:** Treine modelos (SVM, DTC).
    * ✅ **Validação:** Replique a acurácia do trabalho de referência.
    * 🔎 **Clusterização:** Descubra padrões sem saber os rótulos.
    
    👉 *Use esta aba para gerar os números e gráficos estatísticos para seu TCC.*
    """)

st.divider()

st.warning("""
**Instruções de Uso:**
1. Navegue pelo **Menu Lateral** à esquerda.
2. Certifique-se que o banco de dados Docker está rodando.
3. Comece pelo **Explorador** para inspecionar os dados, depois vá ao **Dashboard** para processá-los.
""")