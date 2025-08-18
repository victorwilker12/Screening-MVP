import requests
import streamlit as st
import pandas as pd

st.set_page_config(page_title='Automação Inteligente', layout='wide', page_icon=':robot:')

t1, t2 = st.columns((0.07, 1))

t2.title("🤖 Automação Inteligente de Resumo e Classificação de Demandas Operacionais")
t2.markdown("develop by: Victor Wilker")

uploaded_file = st.file_uploader("Choose a file", type=["csv"])

if uploaded_file is not None:
    if uploaded_file.name.endswith(".csv"):
        files = {"file": (uploaded_file.name, uploaded_file.getvalue(), "text/csv")}
        with st.spinner("Processando..."):
            response_report = requests.post("http://api-ai:8000/v1/generate-summary", files=files)
            response_category = requests.post("http://api-ai:8000/v1/categorize-tickets", files=files)
        st.success("Tickets Processados com Sucesso!")
        df = pd.read_json(response_report.json())
        df_category = pd.read_json(response_category.json())

        categoria_counts = df_category['categoria'].value_counts()
        cols = st.columns(df_category['categoria'].nunique())
        for i, (categoria, count) in enumerate(categoria_counts.items()):
            with cols[i]:
                st.markdown(f"### {categoria}")
                st.metric(label="Total", value=count)
                st.caption(f"Porcentagem: {count / len(df) * 100:.1f}%")
        idx_categorias = df_category['categoria'].value_counts().index.tolist()

        for i, categoria in enumerate(idx_categorias):
            with cols[i]:
                st.markdown(f"## Equipe de {categoria}")
                tickets = df_category[df_category['categoria'] == categoria]['ticket_id'].tolist()
                st.write("IDs:", ", ".join(tickets))

        st.markdown(f"### TABELA DE TICKETS")
        csv = df.to_csv(index=False).encode("utf-8")
        st.download_button(
            label="⬇️ Exportar CSV",
            data=csv,
            file_name="tickets.csv",
            mime="text/csv"
        )
        st.dataframe(df)
    else:
        text_data = uploaded_file.read().decode("utf-8")
        st.text_area("File Content", text_data, height=300)