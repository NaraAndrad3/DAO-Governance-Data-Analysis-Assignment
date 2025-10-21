import pandas as pd
import json
from google import genai
from google.genai import types
from tqdm import tqdm
import os
import time


INPUT_CSV = "compound_dao_processed.csv"
OUTPUT_CSV = "compound_dao_final_results.csv"


MODEL_NAME = "gemini-2.5-flash"
SLEEP_TIME = 1.5 # Pausa entre requisições para evitar limites e ter cobrança 


try:
    client = genai.Client()
    print("Cliente Gemini inicializado com sucesso.")
except Exception as e:
    print("ERRO: Não foi possível inicializar o cliente Gemini.")
    print("Certifique-se de que a variável de ambiente GEMINI_API_KEY está definida.")
    print(e)
    exit()


DAO_CATEGORIES = [
    "Governance", "Treasury & Budgeting", "Communications", 
    "Organization & Service Providers", "Protocol Upgrades & Releases", 
    "Parameter Change", "Integrations & Assets", "Research & Development", 
    "Token Operations", "Security & Incident Response", "Legal and Regulatory"
]

analysis_schema = types.Schema(
    type=types.Type.OBJECT,
    properties={
        "summary": types.Schema(
            type=types.Type.STRING, 
            description="Resumo conciso da proposta em 3 frases: propósito, escopo e contexto."
        ),
        "keywords": types.Schema(
            type=types.Type.ARRAY, 
            items=types.Schema(type=types.Type.STRING),
            description="Lista de 3 palavras-chave representativas."
        ),
        "sentiment": types.Schema(
            type=types.Type.STRING, 
            enum=["positive", "negative", "neutral"],
            description="Sentimento geral da discussão. Baseado em 'full_discussion_clean'."
        ),
        "importance_level": types.Schema(
            type=types.Type.STRING, 
            enum=["low", "medium", "high", "very high"],
            description="Nível de importância da proposta."
        ),
        "top_interest": types.Schema(
            type=types.Type.STRING, 
            description="O principal tópico de interesse. Ex: 'treasury', 'governance reform', 'protocol parameters'."
        ),
        "category": types.Schema(
            type=types.Type.STRING, 
            enum=DAO_CATEGORIES,
            description="Classifique a proposta em uma das 11 categorias exatas definidas (enum)."
        ),
    },
    required=["summary", "keywords", "sentiment", "importance_level", "top_interest", "category"]
)

def get_prompt(title, main_post_clean, full_discussion_clean):
    """Cria o prompt com todas as instruções de análise."""
    
    return f"""
    Analise a seguinte proposta de governança DAO e sua discussão.
    
    ## Proposta: {title}
    
    ## Conteúdo da Proposta (Post Principal):
    {main_post_clean}
    
    ## Discussão/Comentários da Comunidade:
    {full_discussion_clean}
    
    Instruções de Extração:
    1. **Summary:** Resuma o propósito, escopo e contexto da proposta em EXATAMENTE três frases.
    2. **Keywords:** Forneça 3 palavras-chave (tokens) que a representem.
    3. **Sentiment:** Determine o sentimento geral da discussão ('positive', 'negative' ou 'neutral').
    4. **Importance Level:** Classifique a importância em 'low', 'medium', 'high' ou 'very high'.
    5. **Top Interest:** Identifique o principal tópico de interesse da comunidade (Ex: 'Treasury', 
        'Protocol Parameters', 'Governance Reform').
    6. **Category:** Classifique a proposta em UMA das 11 categorias exatas de DAOs conforme o paper 
        "Fairness in Token Delegation".
    
    Retorne a análise estritamente no formato JSON fornecido.
    """


def analyze_proposal(row):
    """Chama o LLM para analisar uma única linha (proposta) com melhor tratamento de erro."""
    
    if pd.notna(row['summary']) and row['summary'] != '':
        return row 

    prompt = get_prompt(
        row['title'],
        row['main_post_clean'],
        row['full_discussion_clean']
    )
    
    try:
        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=[prompt],
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                response_schema=analysis_schema
            )
        )
        
        # *** ADICIONAMOS ESTA VERIFICAÇÃO CHAVE ***
        if not response.text or response.text.strip() == "":
             # Se o texto da resposta estiver vazio (geralmente por bloqueio de conteúdo)
            raise ValueError("Resposta do LLM vazia. Possível bloqueio de conteúdo.")

        # O resultado vem como uma string JSON que deve ser parseada
        json_result = json.loads(response.text)
        
        # Mapeia os resultados para a linha do DataFrame
        row['summary'] = json_result.get('summary')
        row['keywords'] = ", ".join(json_result.get('keywords', [])) 
        row['sentiment'] = json_result.get('sentiment')
        row['importance_level'] = json_result.get('importance_level')
        row['top_interest'] = json_result.get('top_interest')
        row['category'] = json_result.get('category')
        
    except (ValueError, json.JSONDecodeError) as e:
        # Captura o novo erro de resposta vazia E erros de JSON
        print(f"\n[ERRO DE DADOS/PARSING {row['proposal_id']}]: {e}. Resposta bruta: {getattr(response, 'text', 'N/A')}")
        row['summary'] = "DATA_ERROR"
        
    except Exception as e:
        # Captura outros erros de rede/API
        print(f"\n[ERRO GERAL/API {row['proposal_id']}]: {e}")
        row['summary'] = "API_ERROR"
        
    time.sleep(SLEEP_TIME) 
    return row


if __name__ == "__main__":
    df = pd.read_csv(INPUT_CSV)
    
    
    df[['summary', 'keywords', 'sentiment', 'importance_level', 'top_interest', 'category']] = \
        df[['summary', 'keywords', 'sentiment', 'importance_level', 'top_interest', 'category']].fillna('')
    
    print(f"Iniciando análise com LLM em {len(df)} propostas...")
    
   
    tqdm.pandas(desc="Analisando Propostas com LLM")
    df = df.progress_apply(analyze_proposal, axis=1)


    df.to_csv(OUTPUT_CSV, index=False)
    print(f"\nAnálise concluída. Resultados salvos em '{OUTPUT_CSV}'.")
    

    failed_count = (df['summary'] == 'ANALYSIS_FAILED').sum()
    print(f"Total de falhas na análise (verifique os logs): {failed_count}")