import os
from dotenv import load_dotenv
import streamlit as st
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage
from langchain_core.tools import StructuredTool
from langchain_core.runnables import RunnableSequence

from tools.analyze_project import analyze_project_tool
from tools.create_specification import create_specification_tool
from utils.tracking import count_tokens, log_token_usage, compare_token_usage, client

# ==========================================================
# ⚙️ Inicialização
# ==========================================================
load_dotenv()
MODEL_NAME = "gpt-4o"

llm = ChatOpenAI(
    temperature=0.7,
    model=MODEL_NAME,
    api_key=os.getenv("OPENAI_API_KEY"),
)

# ==========================================================
# 🧩 Funções auxiliares
# ==========================================================
def init_session_state():
    if 'messages' not in st.session_state:
        st.session_state.messages = []

# ==========================================================
# 🚀 Aplicação Streamlit
# ==========================================================
def main():
    st.set_page_config(page_title="Agencia de Serviços de IA", layout="wide")
    init_session_state()
    st.title("🚀 Agencia de Serviços de IA")

    if not os.getenv("OPENAI_API_KEY"):
        st.error("⚠️ OPENAI_API_KEY não encontrado no .env.")
        return

    # ==============================
    # 🧾 Formulário de projeto
    # ==============================
    with st.form("project_form"):
        st.subheader("Detalhes do Projeto")

        project_name = st.text_input("Nome do Projeto")
        project_description = st.text_area("Descrição do Projeto")
        col1, col2 = st.columns(2)
        with col1:
            project_type = st.selectbox(
                "Tipo de Projeto",
                ["Web Application", "Mobile App", "API Development",
                 "Data Analytics", "AI/ML Solution", "Other"]
            )
            timeline = st.selectbox("Prazo Esperado", ["1-2 months", "3-4 months", "5-6 months", "6+ months"])
        with col2:
            budget_range = st.selectbox(
                "Budget Range",
                ["$10k-$25k", "$25k-$50k", "$50k-$100k", "$100k+"]
            )
            priority = st.selectbox("Priority", ["High", "Medium", "Low"])

        tech_requirements = st.text_area("Technical Requirements (optional)")
        special_considerations = st.text_area("Special Considerations (optional)")

        submitted = st.form_submit_button("Analyze Project")

        # ==========================================================
        # ⚙️ Execução da análise e rastreamento
        # ==========================================================
        if submitted and project_name and project_description:
            try:
                sequence = RunnableSequence(
                    first=analyze_project_tool,
                    middle=create_specification_tool
                )

                with st.spinner("Analyzing project and creating specification..."):
                    project_input = {
                        "project_name": project_name,
                        "project_description": project_description,
                        "project_type": project_type,
                        "budget_range": budget_range,
                        "timeline": timeline,
                        "priority": priority,
                        "technical_requirements": tech_requirements,
                        "special_considerations": special_considerations,
                    }

                    # 🧮 Contagem de tokens de entrada
                    input_text = str(project_input)
                    input_tokens = count_tokens(MODEL_NAME, input_text)

                    # 🧠 Execução das ferramentas
                    analysis_result = analyze_project_tool.invoke(project_input)
                    spec_result = create_specification_tool.invoke({
                        **project_input,
                        "analysis": analysis_result
                    })

                    # 🧮 Contagem de tokens de saída
                    output_text = str(analysis_result) + str(spec_result)
                    output_tokens = count_tokens(MODEL_NAME, output_text)

                    # 📊 Registrar no LangSmith e localmente
                    log_data = {
                        "model": MODEL_NAME,
                        "input_tokens": input_tokens,
                        "output_tokens": output_tokens,
                        "project_name": project_name,
                    }
                    log_token_usage(log_data)
                    client.create_run(
                        name=f"Project Analysis - {project_name}",
                        inputs=project_input,
                        outputs={"analysis": analysis_result, "spec": spec_result},
                        metadata={"token_usage": log_data},
                    )

                    # 🖥️ Exibir resultados
                    st.success("✅ Analysis completed successfully!")
                    tabs = st.tabs(["Project Analysis", "Technical Specification", "Token Metrics"])
                    with tabs[0]:
                        st.json(analysis_result)
                    with tabs[1]:
                        st.json(spec_result)
                    with tabs[2]:
                        stats = compare_token_usage()
                        st.metric("Input Tokens (this run)", input_tokens)
                        st.metric("Output Tokens (this run)", output_tokens)
                        st.write("📊 Histórico geral:")
                        st.json(stats)

            except Exception as e:
                st.error(f"❌ Error: {str(e)}")

    with st.sidebar:
        st.subheader("Options")
        if st.button("Clear History"):
            st.session_state.messages = []
            st.rerun()

if __name__ == "__main__":
    main()
