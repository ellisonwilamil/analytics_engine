import streamlit as st

st.set_page_config(
    page_title="TCC - Análise de Falhas",
    page_icon="⚙️",
    layout="wide"
)

st.title("🔩 Sistema de Diagnóstico de Falhas em Máquinas Rotativas")

st.markdown("""
### Bem-vindo à Bancada Virtual

Este sistema permite a análise comparativa entre métodos de detecção de falhas utilizando **Vibração/Corrente** (Baseline) e **Áudio** (Proposta).

**Estrutura do Sistema:**
1.  **⚙️ Configuração:** Defina os parâmetros do experimento (quais sensores, quais algoritmos).
2.  **📊 Análise:** Carregue uma configuração, treine os modelos e visualize os clusters/matrizes de confusão.

---
*Base de Dados: PostgreSQL (Local via Docker)*
""")
