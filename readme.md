# 🚀 AI Services Agency

Uma aplicação Streamlit que utiliza múltiplos agentes de IA para analisar projetos de forma colaborativa, fornecendo análises estratégicas, especificações técnicas e planos de implementação.

## 📋 Visão Geral

O AI Services Agency oferece duas diferentes abordagens para análise de projetos:

1. **Agency Swarm Version** (agency.py): Utiliza múltiplos agentes especializados que colaboram entre si para fornecer uma análise abrangente.
2. **LangChain Version** (main.py): Implementação baseada em LangChain com ferramentas personalizadas para análise de projetos.

Cada abordagem simula uma agência completa de serviços de TI, onde diferentes agentes especializados trabalham em conjunto para avaliar e planejar projetos.

## 🤖 Agentes e Suas Funções (Agency Swarm Version)

### 1. **Project Director (CEO)**
- **Responsabilidade**: Análise estratégica do projeto
- **Ferramentas**: `AnalyzeProjectRequirements`
- **Função**: Avalia viabilidade do projeto, complexidade, timeline e compatibilidade com o orçamento
- **Output**: Análise completa incluindo requisitos de arquitetura escalável, segurança e integração de APIs

### 2. **Technical Architect (CTO)**
- **Responsabilidade**: Especificação técnica
- **Ferramentas**: `CreateTechnicalSpecification`
- **Função**: Define a arquitetura do sistema e tecnologias core
- **Output**: Especificação técnica com tipo de arquitetura, stack tecnológica e requisitos de escalabilidade

### 3. **Product Manager**
- **Responsabilidade**: Gestão de escopo e roadmap
- **Função**: Define requisitos do produto, features potenciais e roadmap de desenvolvimento
- **Output**: Plano de produto com foco em product-market fit

### 4. **Lead Developer**
- **Responsabilidade**: Implementação técnica
- **Função**: Planeja implementação, estima esforços, analisa viabilidade técnica e custos de infraestrutura cloud
- **Output**: Plano detalhado de implementação com stack recomendada e estimativas de custo

### 5. **Client Success Manager**
- **Responsabilidade**: Estratégia de sucesso do cliente
- **Função**: Garante satisfação do cliente, gerencia expectativas e desenvolve estratégia go-to-market
- **Output**: Plano de aquisição de clientes e estratégia de mercado

## 🔧 Funcionalidades Principais

### Agency Swarm Version
O sistema utiliza duas ferramentas customizadas baseadas em `BaseTool`:

#### **AnalyzeProjectRequirements**
```python
Parâmetros:
- project_name: Nome do projeto
- project_description: Descrição e objetivos
- project_type: Tipo (Web Application, Mobile App, API Development, Data Analytics, AI/ML Solution, Other)
- budget_range: Faixa orçamentária ($10k-$25k até $100k+)
```

#### **CreateTechnicalSpecification**
```python
Parâmetros:
- architecture_type: monolithic, microservices, serverless, hybrid
- core_technologies: Lista de tecnologias principais (separadas por vírgula)
- scalability_requirements: high, medium, low
```

### LangChain Version
O sistema também inclui ferramentas baseadas em LangChain:

#### **Analyze Project Tool**
- Realiza análise detalhada do projeto
- Avalia viabilidade e complexidade
- Considera orçamento e timeline

#### **Create Specification Tool**
- Gera especificações técnicas baseadas na análise
- Define stack tecnológica e arquitetura
- Considera requisitos de escalabilidade

### Fluxo de Trabalho (Agency Swarm Version)

1. **Entrada de Dados**: Usuário fornece detalhes do projeto via formulário
2. **Análise Estratégica**: CEO analisa requisitos e viabilidade
3. **Especificação Técnica**: CTO cria especificações baseadas na análise do CEO
4. **Planejamento de Produto**: PM desenvolve roadmap e features
5. **Plano de Implementação**: Developer detalha implementação técnica e custos
6. **Estratégia de Cliente**: Client Manager define go-to-market

### Colaboração entre Agentes

A agência configura múltiplos canais de comunicação:
```python
[ceo, cto]                    # CEO ↔ CTO
[ceo, product_manager]        # CEO ↔ PM
[ceo, developer]              # CEO ↔ Developer
[ceo, client_manager]         # CEO ↔ Client Manager
[cto, developer]              # CTO ↔ Developer
[product_manager, developer]   # PM ↔ Developer
[product_manager, client_manager] # PM ↔ Client Manager
```

## 🛠️ Requisitos Técnicos

### Dependências
```bash
streamlit
python-dotenv
langchain
langchain-core
langchain-openai
langsmith
pydantic
tiktoken
agency-swarm
openai
```

### Instalação
```bash
pip install -r requirements.txt
```

## 🚀 Como Usar

### Agency Swarm Version (agency.py)

#### 1. Configuração Inicial
```bash
streamlit run agency.py
```

#### 2. Fornecer API Key
- Acesse a sidebar
- Insira sua OpenAI API Key
- Obtenha em: https://platform.openai.com/api-keys

#### 3. Preencher Formulário
Complete os seguintes campos:
- **Project Name**: Nome do projeto
- **Project Description**: Descrição detalhada e objetivos
- **Project Type**: Selecione o tipo adequado
- **Expected Timeline**: Prazo estimado
- **Budget Range**: Faixa orçamentária
- **Project Priority**: Alta, Média ou Baixa
- **Technical Requirements** (opcional): Requisitos técnicos específicos
- **Special Considerations** (opcional): Informações adicionais

#### 4. Analisar Projeto
Clique em "Analyze Project" e aguarde as análises dos agentes.

#### 5. Revisar Resultados
Os resultados são apresentados em 5 abas:
- CEO's Project Analysis
- CTO's Technical Specification
- Product Manager's Plan
- Developer's Implementation
- Client Success Strategy

### LangChain Version (main.py)

#### 1. Configuração Inicial
Configure sua chave API no arquivo `.env`:
```env
OPENAI_API_KEY=sua_chave_aqui
```

#### 2. Executar o aplicativo
```bash
streamlit run main.py
```

#### 3. Preencher Formulário
Campos semelhantes ao Agency Swarm Version, mas com análise mais focada em tokens e métricas.

#### 4. Revisar Resultados
Os resultados são apresentados em 3 abas:
- Project Analysis
- Technical Specification
- Token Metrics

## 📊 Recursos Adicionais

### Histórico de Análises
- Marque "Show Analysis History" na sidebar para visualizar análises anteriores (Agency Swarm Version)
- Use "Clear History" para limpar o histórico

### Rastreamento de Tokens
A versão LangChain inclui rastreamento de uso de tokens:
- Contagem detalhada de tokens de entrada e saída
- Estatísticas históricas
- Integração com LangSmith para rastreamento de execuções

### Estado Compartilhado
Os agentes utilizam `shared_state` para compartilhar informações:
- `project_analysis`: Resultado da análise do CEO
- `technical_specification`: Especificações técnicas do CTO

### Modo Assíncrono
A agência opera em `async_mode='threading'` para processamento eficiente.

## ⚙️ Configurações dos Agentes

Cada agente possui configurações específicas de temperatura:
- **CEO**: 0.7 (mais criativo para análise estratégica)
- **CTO**: 0.5 (balanceado para decisões técnicas)
- **Product Manager**: 0.4 (mais focado)
- **Developer**: 0.3 (muito preciso para implementação)
- **Client Manager**: 0.6 (empático e estratégico)

## 📁 Estrutura de Arquivos

```
.
├── agency.py                # Versão com agency-swarm
├── main.py                  # Versão com langchain
├── requirements.txt         # Dependências do projeto
├── .env                     # Variáveis de ambiente
├── tools/                   # Ferramentas personalizadas
│   ├── analyze_project.py
│   └── create_specification.py
├── utils/                   # Utilitários
│   └── tracking.py
└── README.md               # Este arquivo
```

## 🔒 Segurança

- API Keys são armazenadas apenas na sessão do Streamlit ou no arquivo .env
- Não são persistidas em disco (exceto no .env que deve ser protegido)
- Use sempre chaves com permissões apropriadas
- O arquivo .env está incluído no .gitignore para proteção

## 🎯 Casos de Uso Ideais

- **Startups**: Avaliação de MVPs e planejamento de produtos
- **Empresas**: Análise de viabilidade de novos projetos
- **Consultoria**: Propostas técnicas e comerciais
- **Desenvolvimento**: Planejamento técnico detalhado

## 📝 Notas Importantes

- Certifique-se de ter créditos suficientes na sua conta OpenAI
- Análises complexas podem levar alguns minutos
- Todas as análises são baseadas em modelos de IA e devem ser revisadas por profissionais
- A versão LangChain inclui rastreamento de tokens para controle de custos

## 🤝 Contribuindo

Para melhorias e sugestões, considere:
- Adicionar novos tipos de projetos
- Expandir ferramentas dos agentes
- Melhorar prompts de instrução
- Adicionar exportação de relatórios
- Melhorar a integração entre as duas versões

## 📄 Licença

Este projeto é fornecido como exemplo educacional.

---

**Desenvolvido com agency-swarm, LangChain e Streamlit**