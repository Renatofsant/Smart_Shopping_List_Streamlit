import streamlit as st
import pandas as pd

# 1. Configuração de Tela e Tema Responsivo
st.set_page_config(
    page_title="Smart Shopping List",
    page_icon="🛒",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Estilização CSS Customizada para visual Moderno e Clean
st.markdown("""
    <style>
    .main {background-color: #f8f9fa;}
    .metric-card {
        background-color: white;
        padding: 18px;
        border-radius: 12px;
        box-shadow: 0 4px 6px rgba(0,0,0,0.05);
        border-left: 5px solid #2c3e50;
        margin-bottom: 15px;
    }
    .sector-header {
        background-color: #2c3e50;
        color: white;
        padding: 8px 12px;
        border-radius: 6px;
        margin-top: 20px;
        font-weight: bold;
    }
    </style>
""", unsafe_allow_html=True)

# 2. Banco de Dados Inicial Estruturado e Ordenado por Setor
if 'lista_compras' not in st.session_state:
    dados_iniciais = {
        "Setor": [
            "Açougue", "Açougue", "Açougue", "Açougue",
            "Hortifruti", "Hortifruti", "Hortifruti", "Hortifruti",
            "Laticínios & Frios", "Laticínios & Frios", "Laticínios & Frios",
            "Limpeza", "Limpeza", "Limpeza",
            "Padaria", "Padaria", "Padaria"
        ],
        "Item": [
            "Alcatra (kg)", "Coxa de Frango (kg)", "Patinho Moído (kg)", "Peito de Frango (kg)",
            "Banana Prata (kg)", "Batata Inglesa (kg)", "Cebola (kg)", "Tomate Italiano (kg)",
            "Leite Integral (L)", "Mussarela Fatiada (kg)", "Presunto Cozido (kg)",
            "Amaciante de Roupa (L)", "Desinfetante (L)", "Papel Higiênico (cx)",
            "Biscoito Cream Cracker", "Pão de Forma", "Pão Francês (kg)"
        ],
        "Quantidade": [1.0] * 17,
        "Valor Médio": [42.00, 12.50, 32.90, 18.00, 6.50, 5.20, 4.80, 7.90, 4.50, 45.00, 32.00, 14.90, 8.50, 15.90,
                        4.20, 7.50, 14.00],
        "Valor Real": [0.00] * 17
    }
    st.session_state.lista_compras = pd.DataFrame(dados_iniciais)

# Title da App
st.title("🛒 Lista de Compras Inteligente")
st.caption("Desenvolvido para alta performance em PCs e Smartphones.")

# Campo para nome do Mercado
nome_mercado = st.text_input("🏢 Nome do Supermercado / Estabelecimento", value="Supermercado Padrão")

# 3. Sidebar / Área de inserção manual de novos itens rápidos
with st.expander("➕ Adicionar Novo Item Personalizado"):
    col_add1, col_add2, col_add3 = st.columns([2, 2, 1])
    with col_add1:
        novo_item = st.text_input("Nome do Produto")
    with col_add2:
        novo_setor = st.selectbox("Setor correspondente",
                                  ["Açougue", "Hortifruti", "Laticínios & Frios", "Limpeza", "Padaria",
                                   "Mercearia / Outros"])
    with col_add3:
        btn_adicionar = st.button("Adicionar")

    if btn_adicionar and novo_item:
        nova_linha = pd.DataFrame({
            "Setor": [novo_setor], "Item": [novo_item], "Quantidade": [1.0], "Valor Médio": [0.00], "Valor Real": [0.00]
        })
        st.session_state.lista_compras = pd.concat([st.session_state.lista_compras, nova_linha], ignore_index=True)
        st.session_state.lista_compras = st.session_state.lista_compras.sort_values(by=["Setor", "Item"]).reset_index(
            drop=True)
        st.success(f"'{novo_item}' adicionado com sucesso!")

# 4. Renderização Dinâmica e Input Otimizado para Mobile
df = st.session_state.lista_compras

setores = df["Setor"].unique()
updated_rows = []

st.subheader("📝 Itens da Lista (Insira os valores coletados no corredor)")

for setor in setores:
    st.markdown(f"<div class='sector-header'>{setor.upper()}</div>", unsafe_allow_html=True)
    df_setor = df[df["Setor"] == setor].sort_values(by="Item")

    for idx, row in df_setor.iterrows():
        # Layout em colunas dinâmicas que colapsam perfeitamente no celular
        c1, c2, c3, c4 = st.columns([3, 1, 2, 2])

        with c1:
            st.markdown(f"<div style='padding-top: 25px; font-weight: 500;'>{row['Item']}</div>",
                        unsafe_allow_html=True)
        with c2:
            qtd = st.number_input("Qtd", min_value=0.1, value=float(row['Quantidade']), step=0.1, key=f"qty_{idx}")
        with c3:
            v_med = st.number_input("Média (R$)", min_value=0.0, value=float(row['Valor Médio']), step=0.5,
                                    key=f"med_{idx}")
        with c4:
            v_real = st.number_input("Real (R$)", min_value=0.0, value=float(row['Valor Real']), step=0.5,
                                     key=f"real_{idx}")

        # Cálculos de Totalizadores das Linhas
        tot_med = qtd * v_med
        tot_real = qtd * v_real
        dif = tot_real - tot_med

        updated_rows.append({
            "Setor": setor, "Item": row['Item'], "Quantidade": qtd,
            "Valor Médio": v_med, "Valor Real": v_real,
            "Total Médio": tot_med, "Total Real": tot_real, "Diferença": dif
        })

# Atualiza o DataFrame final com as edições em tempo real
df_final = pd.DataFrame(updated_rows)

# 5. Dashboard Analítico (Cards de Cálculo Financeiro)
st.markdown("---")
st.subheader(f"📊 Resumo Financeiro - {nome_mercado}")

total_medio_compra = df_final["Total Médio"].sum()
total_real_compra = df_final["Total Real"].sum()
balanco_geral = total_real_compra - total_medio_compra

c_dash1, c_dash2, c_dash3 = st.columns(3)

with c_dash1:
    st.markdown(f"""
    <div class='metric-card'>
        <p style='margin:0;color:#7f8c8d;font-size:14px;'>TOTAL ESTIMADO (MÉDIO)</p>
        <h2 style='margin:0;color:#2c3e50;'>R$ {total_medio_compra:,.2f}</h2>
    </div>
    """, unsafe_allow_html=True)

with c_dash2:
    st.markdown(f"""
    <div class='metric-card'>
        <p style='margin:0;color:#7f8c8d;font-size:14px;'>TOTAL REAL COBRADO</p>
        <h2 style='margin:0;color:#2c3e50;'>R$ {total_real_compra:,.2f}</h2>
    </div>
    """, unsafe_allow_html=True)

with c_dash3:
    # Identificação visual de economia ou gasto excessivo
    if balanco_geral < 0:
        cor_balanco = "#2ecc71"  # Verde
        texto_balanco = f"Economia de R$ {abs(balanco_geral):,.2f}"
    elif balanco_geral > 0:
        cor_balanco = "#e74c3c"  # Vermelho
        texto_balanco = f"Gasto a mais de R$ {balanco_geral:,.2f}"
    else:
        cor_balanco = "#7f8c8d"  # Cinza
        texto_balanco = "Empate com a Média"

    st.markdown(f"""
    <div class='metric-card' style='border-left: 5px solid {cor_balanco};'>
        <p style='margin:0;color:#7f8c8d;font-size:14px;'>BALANÇO FINAL</p>
        <h2 style='margin:0;color:{cor_balanco};'>{texto_balanco}</h2>
    </div>
    """, unsafe_allow_html=True)

# Exportador para Excel atualizado caso queira salvar o estado final do app
if st.button("💾 Exportar Dados Atualizados para Excel"):
    df_final.to_excel("Minha_Lista_Atualizada.xlsx", index=False)
    st.success("Arquivo 'Minha_Lista_Atualizada.xlsx' gerado na raiz do projeto!")