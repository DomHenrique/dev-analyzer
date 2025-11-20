from typing import List, Literal, Dict
from agency_swarm import BaseTool
from pydantic import Field

class CreateTechnicalSpecification(BaseTool):
    architecture_type: Literal["monolithic", "microservices", "serverless", "hybrid"] = Field(
        ...,
        description="Proposed architecture type"
    )
    core_technologies: str = Field(
        ...,
        description="Comma-separated list of main technologies and frameworks (e.g. 'Django, React, PostgreSQL')"
    )
    scalability_requirements: Literal["high", "medium", "low"] = Field(
        ...,
        description="Scalability needs"
    )
    data_sensitivity: Literal["low", "medium", "high"] = Field(
        "medium",
        description="How sensitive the data is from a security/compliance perspective"
    )
    hosting_strategy: Literal["single_cloud", "multi_cloud", "on_premise", "hybrid", "self_hosted_vps"] = Field(
        "single_cloud",
        description="Preferred hosting strategy"
    )

    class ToolConfig:
        name = "create_technical_spec"
        description = (
            "Builds a structured technical specification based on the existing "
            "project_analysis stored in shared_state and stores the result under "
            "'technical_specification'."
        )
        one_call_at_a_time = True

    def run(self) -> str:
        """
        Creates a structured technical specification using the project_analysis context.
        Stores a machine-friendly dict in shared_state and returns a markdown spec.
        """
        project_analysis = self.context.get("project_analysis", None)
        if project_analysis is None:
            raise ValueError(
                "No project_analysis found in shared_state. "
                "The CEO must call AnalyzeProjectRequirements before CreateTechnicalSpecification."
            )

        tech_list = [t.strip() for t in self.core_technologies.split(",") if t.strip()]

        spec_data: Dict = {
            "project_name": project_analysis["project_name"],
            "architecture_type": self.architecture_type,
            "core_technologies": tech_list,
            "scalability_requirements": self.scalability_requirements,
            "data_sensitivity": self.data_sensitivity,
            "hosting_strategy": self.hosting_strategy,
            "linked_analysis": project_analysis,  # Keep reference if needed
        }

        self.context.set("technical_specification", spec_data)

        markdown_spec = f"""
# Technical Specification – {project_analysis['project_name']}

## 1. Architecture
- **Type:** {self.architecture_type}
- **Hosting Strategy:** {self.hosting_strategy}
- **Scalability Requirements:** {self.scalability_requirements.capitalize()}
- **Data Sensitivity:** {self.data_sensitivity.capitalize()}

## 2. Core Technologies
{"".join(f"- {t}\n" for t in tech_list)}
- **Low-Code/Self-Hosted Options:** n8n, Typebot, Coolify (if applicable)

## 3. Business & Strategic Context (from Analysis)
- **Project Type:** {project_analysis['project_type']}
- **Budget Range:** {project_analysis['budget_range']}
- **Business Stage:** {project_analysis['business_stage']}
- **Risk Tolerance:** {project_analysis['risk_tolerance']}
- **Complexity:** {project_analysis['complexity']} – {project_analysis['complexity_comment']}

## 4. Requisitos Chave
{"".join(f"- {req}\n" for req in project_analysis['key_requirements'])}

## 5. Estrutura do Projeto Sugerida
- **Frontend:** React/Next.js (ou Low-Code)
- **Backend:** Python/FastAPI (ou n8n workflows)
- **Database:** PostgreSQL (Supabase ou Self-Hosted)
- **DevOps:** Docker, GitHub Actions, Coolify

## 6. Plano de Implementação (Passo a Passo)
1. **Planejamento (Semana 1-2):** Definição de escopo, design de UI/UX e aprovação do cliente.
2. **Configuração de Ambiente (Semana 2):** Setup de VPS, repositórios e CI/CD.
3. **Desenvolvimento MVP (Semana 3-{project_analysis.get('timeline', 'N/A').split('-')[0] if '-' in project_analysis.get('timeline', '') else '8'}):** Implementação das features core.
4. **Testes e QA:** Testes unitários, integração e UAT com cliente.
5. **Deploy e Entrega:** Lançamento em produção e treinamento.

## 7. Necessário do Cliente
- Acesso a contas de domínio/DNS.
- Brand book (logos, cores, fontes).
- Definição clara de regras de negócio.
- Feedback rápido nas etapas de validação.

## 8. Contexto de Prazo
- **Prazo Estipulado:** {project_analysis.get('timeline', 'Não informado')}
- **Viabilidade:** O prazo parece adequado para o escopo definido, assumindo rápida aprovação de design.
"""
        return markdown_spec.strip()
