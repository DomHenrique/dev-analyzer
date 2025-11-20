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
        if self._shared_state.get("project_analysis", None) is not None:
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
            complexity_comment = "High technical complexity with early-stage product maturity."
        elif self.business_stage in ["growing", "established"] and base_complexity == "high":
            complexity_comment = "High complexity, but the business stage suggests higher readiness."
        else:
            complexity_comment = "Moderate complexity for the given stage."

        # Recomendações gerais
        requirements: List[str] = ["Scalable architecture", "Security", "API integration"]

        if "AI" in self.project_type or "ML" in self.project_type:
            requirements.append("Data pipelines and model lifecycle management")
        if self.risk_tolerance == "low":
            requirements.append("Conservative release strategy and extensive testing")
        if self.extra_notes:
            requirements.append("Special considerations: " + self.extra_notes)

        analysis_data: Dict = {
            "project_name": self.project_name,
            "project_type": self.project_type,
            "budget_range": self.budget_range,
            "business_stage": self.business_stage,
            "risk_tolerance": self.risk_tolerance,
            "complexity": base_complexity,
            "complexity_comment": complexity_comment,
            "key_requirements": requirements,
            "raw_description": self.project_description,
        }

        # Salva em shared_state para outros agentes (CTO, PM, Dev, CS)
        self._shared_state.set("project_analysis", analysis_data)

        # Retorna um markdown padronizado para o agente responder bonitinho
        markdown_summary = f"""
# Strategic Project Analysis – {self.project_name}

## 1. Project Overview
- **Type:** {self.project_type}
- **Budget Range:** {self.budget_range}
- **Business Stage:** {self.business_stage}
- **Risk Tolerance:** {self.risk_tolerance}

## 2. Complexity Assessment
- **Complexity Level:** {base_complexity.capitalize()}
- **Comment:** {complexity_comment}

## 3. Key Requirements & Focus Areas
{"".join(f"- {req}\n" for req in requirements)}

## 4. Notes from Description
{self.project_description}
"""
        return markdown_summary.strip()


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
    hosting_strategy: Literal["single_cloud", "multi_cloud", "on_premise", "hybrid"] = Field(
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
        project_analysis = self._shared_state.get("project_analysis", None)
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

        self._shared_state.set("technical_specification", spec_data)

        markdown_spec = f"""
# Technical Specification – {project_analysis['project_name']}

## 1. Architecture
- **Type:** {self.architecture_type}
- **Hosting Strategy:** {self.hosting_strategy}
- **Scalability Requirements:** {self.scalability_requirements.capitalize()}
- **Data Sensitivity:** {self.data_sensitivity.capitalize()}

## 2. Core Technologies
{"".join(f"- {t}\n" for t in tech_list)}

## 3. Business & Strategic Context (from Analysis)
- **Project Type:** {project_analysis['project_type']}
- **Budget Range:** {project_analysis['budget_range']}
- **Business Stage:** {project_analysis['business_stage']}
- **Risk Tolerance:** {project_analysis['risk_tolerance']}
- **Complexity:** {project_analysis['complexity']} – {project_analysis['complexity_comment']}

## 4. Key Requirements
{"".join(f"- {req}\n" for req in project_analysis['key_requirements'])}
"""
        return markdown_spec.strip()
