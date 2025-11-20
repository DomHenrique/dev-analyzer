import os
from dotenv import load_dotenv
import streamlit as st

from tools.analyze_project import AnalyzeProjectRequirements
from tools.create_specification import CreateTechnicalSpecification

from utils.tracking import (
    count_tokens,
    log_token_usage,
    compare_token_usage,
    client
)

# ==========================================================
# ⚙️ Inicialização
# ==========================================================
load_dotenv()

MODEL_NAME = "gpt-4o"

# ==========================================================
# 🧩 Funções auxiliares
# ==========================================================
def init_session_state():
    if "messages" not in st.session_state:
        st.session_state.messages = []

# ==========================================================
# 🚀 Aplicação Streamlit
# ==========================================================
def main():
    st.set_page_config(page_title="HN Performance Digital - Serviços de IA", layout="wide")
    init_session_state()

    st.title("🚀 HN Performance Digital - Serviços de IA")

    openai_key = os.getenv("OPENAI_API_KEY")
    if not openai_key:
        st.error("⚠️ OPENAI_API_KEY não encontrado no .env.")
        return

    # -------------------------
    # FORMULÁRIO DE PROJETO
    # -------------------------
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
            timeline = st.selectbox(
                "Prazo Esperado",
                ["1-2 months", "3-4 months", "5-6 months", "6+ months"]
            )

        with col2:
            budget_range = st.selectbox(
                "Budget Range",
                ["$10k-$25k", "$25k-$50k", "$50k-$100k", "$100k+"]
            )
            priority = st.selectbox(
                "Priority",
                ["High", "Medium", "Low"]
            )

        tech_requirements = st.text_area("Technical Requirements (optional)")
        special_considerations = st.text_area("Special Considerations (optional)")

        submitted = st.form_submit_button("Analyze Project")

        if submitted and project_name and project_description:
            try:
                with st.spinner("🔍 Analisando projeto usando tools PRO..."):
                    # ==========================================================
                    # 1️⃣ Montar input base
                    # ==========================================================
                    project_input = {
                        "project_name": project_name,
                        "project_description": project_description,
                        "project_type": project_type,
                        "budget_range": budget_range,
                        "timeline": timeline,
                        # Campos obrigatórios dos tools PRO:
                        "business_stage": "idea",
                        "risk_tolerance": "medium",
                        "extra_notes": f"{tech_requirements}\n{special_considerations}",
                    }

                    # ==========================================================
                    # 2️⃣ Tokens de entrada
                    # ==========================================================
                    input_tokens = count_tokens(MODEL_NAME, str(project_input))

                    # ==========================================================
                    # 3️⃣ EXECUTAR ANALYZE_PROJECT (CEO TOOL)
                    # ==========================================================
                    analyzer = AnalyzeProjectRequirements(**project_input)
                    analysis_markdown = analyzer.run()

                    # Pega o state gerado pelo tool
                    analysis_json = analyzer.context.get("project_analysis")

                    # ==========================================================
                    # 4️⃣ EXECUTAR CREATE_SPECIFICATION (CTO TOOL)
                    # ==========================================================
                    spec_tool = CreateTechnicalSpecification(
                        architecture_type="hybrid",
                        core_technologies="Python, FastAPI, React, PostgreSQL",
                        scalability_requirements="medium",
                        data_sensitivity="medium",
                        hosting_strategy="single_cloud",
                    )
                    # INJECT SHARED STATE (Copy data)
                    spec_tool.context.set("project_analysis", analyzer.context.get("project_analysis"))
                    
                    spec_markdown = spec_tool.run()
                    spec_json = spec_tool.context.get("technical_specification")

                    # ==========================================================
                    # 5️⃣ Tokens de saída
                    # ==========================================================
                    output_tokens = count_tokens(
                        MODEL_NAME,
                        analysis_markdown + spec_markdown
                    )

                    # ==========================================================
                    # 6️⃣ Registrar uso
                    # ==========================================================
                    log_data = {
                        "model": MODEL_NAME,
                        "input_tokens": input_tokens,
                        "output_tokens": output_tokens,
                        "project_name": project_name,
                    }
                    log_token_usage(log_data)

                    client.create_run(
                        name=f"Project Analysis - {project_name}",
                        run_type="chain",
                        inputs=project_input,
                        outputs={
                            "analysis_markdown": analysis_markdown,
                            "spec_markdown": spec_markdown,
                        },
                        metadata={"token_usage": log_data},
                    )

                    # ==========================================================
                    # 7️⃣ Exibição dos resultados
                    # ==========================================================
                    st.success("🎉 Análise concluída com sucesso!")

                    tabs = st.tabs([
                        "📘 Project Analysis (Markdown)",
                        "📙 Technical Specification (Markdown)",
                        "📊 Token Metrics",
                        "🧩 JSON Data (Interno)"
                    ])

                    with tabs[0]:
                        st.markdown(analysis_markdown)

                    with tabs[1]:
                        st.markdown(spec_markdown)

                    with tabs[2]:
                        st.metric("Input Tokens", input_tokens)
                        st.metric("Output Tokens", output_tokens)
                        st.write(compare_token_usage())

                    with tabs[3]:
                        st.json({
                            "analysis_json": analysis_json,
                            "spec_json": spec_json
                        })

            except Exception as e:
                st.error(f"❌ Error: {str(e)}")

    # =============================
    # SIDEBAR
    # =============================
    with st.sidebar:
        st.subheader("Options")
        if st.button("Clear History"):
            st.session_state.messages = []
            st.rerun()


if __name__ == "__main__":
    main()
