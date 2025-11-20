from typing import List, Literal, Dict, Optional
from agency_swarm import BaseTool
from pydantic import Field

class AnalyzeProjectRequirements(BaseTool):
    project_name: str = Field(..., description="Name of the project")
    project_description: str = Field(..., description="Project description and goals")
    project_type: Literal[
        "Web Application",
        "Mobile App",
        "API Development",
        "Data Analytics",
        "AI/ML Solution",
        "Other"
    ] = Field(..., description="Type of project")
    budget_range: Literal[
        "$10k-$25k",
        "$25k-$50k",
        "$50k-$100k",
        "$100k+"
    ] = Field(..., description="Budget range for the project")
    timeline: str = Field(..., description="Expected timeline for the project")

    # Campos "profissionais" adicionais
    business_stage: Literal[
        "idea",
        "mvp",
        "growing",
        "established"
    ] = Field(
        "idea",
        description="Business maturity stage: idea, mvp, growing, or established"
    )
    risk_tolerance: Literal["low", "medium", "high"] = Field(
        "medium",
        description="How much risk the client is willing to accept"
    )
    extra_notes: Optional[str] = Field(
        None,
        description="Additional context or priorities (e.g. security, cost, speed-to-market)"
    )

    class ToolConfig:
        name = "analyze_project"
        description = (
            "Performs a structured strategic analysis of the project "
            "and stores the result in the shared_state under 'project_analysis'."
        )
        one_call_at_a_time = True

    def run(self) -> str:
        """
        Performs a deterministic, structured analysis and stores:
        - a machine-friendly dict in shared_state['project_analysis']
        - returns a human-friendly markdown summary
        """
        if self.context.get("project_analysis", None) is not None:
            raise ValueError(
                "Project analysis already exists. "
                "Do not call AnalyzeProjectRequirements twice for the same project."
            )

        # Heurísticas simples para deixar a coisa mais inteligente, mesmo sem IA interna
        complexity_map = {
            "Web Application": "medium",
            "Mobile App": "medium",
            "API Development": "medium",
            "Data Analytics": "high",
            "AI/ML Solution": "high",
            "Other": "medium",
        }

        base_complexity = complexity_map.get(self.project_type, "medium")

        # Ajuste por estágio de negócio
        if self.business_stage in ["idea", "mvp"] and base_complexity == "high":
            complexity_comment = "Alta complexidade técnica com maturidade de produto em estágio inicial."
        elif self.business_stage in ["growing", "established"] and base_complexity == "high":
            complexity_comment = "Alta complexidade, mas o estágio do negócio sugere maior prontidão."
        else:
            complexity_comment = "Complexidade moderada para o estágio atual."

        # Recomendações gerais
        requirements: List[str] = ["Arquitetura escalável", "Segurança", "Integração de API"]

        if "AI" in self.project_type or "ML" in self.project_type:
            requirements.append("Pipelines de dados e gerenciamento de ciclo de vida de modelos")
        if self.risk_tolerance == "low":
            requirements.append("Estratégia de lançamento conservadora e testes extensivos")
        if self.extra_notes:
            requirements.append("Considerações especiais: " + self.extra_notes)

        # Recomendações de Low-Code e VPS
        requirements.append("Considere ferramentas Low-Code (n8n, Typebot) para desenvolvimento rápido")
        requirements.append("Considere VPS Self-Hosted (Coolify, Dokku) para eficiência de custos")

        analysis_data: Dict = {
            "project_name": self.project_name,
            "project_type": self.project_type,
            "budget_range": self.budget_range,
            "timeline": self.timeline,
            "business_stage": self.business_stage,
            "risk_tolerance": self.risk_tolerance,
            "complexity": base_complexity,
            "complexity_comment": complexity_comment,
            "key_requirements": requirements,
            "raw_description": self.project_description,
        }

        # Salva em shared_state para outros agentes (CTO, PM, Dev, CS)
        self.context.set("project_analysis", analysis_data)

        # Retorna um markdown padronizado para o agente responder bonitinho
        markdown_summary = f"""
# Análise Estratégica do Projeto – {self.project_name}

## 1. Visão Geral do Projeto
- **Tipo:** {self.project_type}
- **Faixa de Orçamento:** {self.budget_range}
- **Prazo Esperado:** {self.timeline}
- **Estágio do Negócio:** {self.business_stage}
- **Tolerância ao Risco:** {self.risk_tolerance}

## 2. Avaliação de Complexidade
- **Nível de Complexidade:** {base_complexity.capitalize()}
- **Comentário:** {complexity_comment}

## 3. Requisitos Chave e Áreas de Foco
{"".join(f"- {req}\n" for req in requirements)}

## 4. Notas da Descrição
{self.project_description}
"""
        return markdown_summary.strip()
