import os
import json
import logging
import functools
from datetime import datetime
from typing import Dict, Any
from dotenv import load_dotenv
import tiktoken
from langsmith import Client

load_dotenv()

# ==========================================================
# ⚙️ Configuração de Logging
# ==========================================================
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler("app.log"),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# ==========================================================
# 🎯 Inicialização do cliente LangSmith
# ==========================================================
try:
    client = Client(
        api_key=os.getenv("LANGSMITH_API_KEY")
    )
except Exception as e:
    logger.warning(f"LangSmith client initialization failed: {e}")
    client = None

# ==========================================================
# 🔢 Função: Contador de tokens (com cache)
# ==========================================================
@functools.lru_cache(maxsize=1)
def get_encoding(model: str):
    try:
        return tiktoken.encoding_for_model(model)
    except KeyError:
        return tiktoken.get_encoding("cl100k_base")

def count_tokens(model: str, text: str) -> int:
    """
    Conta a quantidade de tokens de um texto com base no modelo OpenAI.
    Usa o encoder nativo da OpenAI para garantir precisão.
    """
    encoding = get_encoding(model)
    return len(encoding.encode(text or ""))

# ==========================================================
# 🧠 Função: Registrar métricas locais
# ==========================================================
def log_token_usage(data: Dict[str, Any], log_file: str = "token_log.jsonl") -> None:
    """
    Armazena métricas de uso em um arquivo JSON Lines local.
    Cada linha representa uma execução de agente/ferramenta.
    """
    data["timestamp"] = datetime.now().isoformat()
    
    # Log via logging module
    logger.info(f"Token usage: {json.dumps(data)}")

    try:
        os.makedirs(os.path.dirname(log_file) or ".", exist_ok=True)
        with open(log_file, "a", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False)
            f.write("\n")
    except Exception as e:
        logger.error(f"Failed to write token log: {e}")

# ==========================================================
# 📈 Função: Comparar consumo médio de tokens
# ==========================================================
def compare_token_usage(log_file: str = "token_log.jsonl") -> Dict[str, Any]:
    """
    Retorna estatísticas comparativas entre execuções passadas.
    """
    if not os.path.exists(log_file):
        return {"message": "Nenhum log encontrado."}

    try:
        with open(log_file, "r", encoding="utf-8") as f:
            logs = [json.loads(line) for line in f.readlines()]

        total = len(logs)
        total_input = sum(log.get("input_tokens", 0) for log in logs)
        total_output = sum(log.get("output_tokens", 0) for log in logs)

        return {
            "total_runs": total,
            "avg_input_tokens": total_input / total if total > 0 else 0,
            "avg_output_tokens": total_output / total if total > 0 else 0,
            "total_input_tokens": total_input,
            "total_output_tokens": total_output,
        }
    except Exception as e:
        logger.error(f"Error comparing token usage: {e}")
        return {"message": "Erro ao ler logs."}
