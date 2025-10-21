import pandas as pd
import json
import re
from bs4 import BeautifulSoup
from tqdm import tqdm

INPUT_FILE = "compound_dao_data.json"
OUTPUT_FILE_CSV = "compound_dao_processed.csv"

def load_data(file_path):
    """Carrega os dados brutos do arquivo JSON."""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        print(f"Erro: Arquivo {file_path} não encontrado.")
        return []

def clean_html(raw_html):
    """Remove tags HTML/XML de uma string de texto."""
    if raw_html is None:
        return ""

    soup = BeautifulSoup(raw_html, 'html.parser')
    text = soup.get_text()
    

    text = re.sub(r'\s+', ' ', text).strip()
    return text

def preprocess_data(data):
    """Processa a lista de dados, limpando HTML e estruturando para análise."""
    processed_list = []

    print("Iniciando pré-processamento e limpeza de HTML...")
    for record in tqdm(data, desc="Processando Propostas"):
        proposal_id = record['proposal_id']
        title = record['title']
        main_post_raw = record['main_post']
        replies_raw = record['replies']
        

        main_post_clean = clean_html(main_post_raw)

        discussion_texts = []
        for reply in replies_raw:
            discussion_texts.append(clean_html(reply['cooked_content']))
            

        full_discussion_text = " ".join(discussion_texts)
        

        processed_record = {
            'proposal_id': proposal_id,
            'title': title,
            'main_post_clean': main_post_clean,
            'full_discussion_clean': full_discussion_text,
            'replies_count': len(replies_raw),
            'summary': None,
            'keywords': None,
            'sentiment': None,
            'importance_level': None,
            'top_interest': None,
            'category': None,
        }
        processed_list.append(processed_record)
        
    return pd.DataFrame(processed_list)


if __name__ == "__main__":
    raw_data = load_data(INPUT_FILE)
    
    if raw_data:
        df = preprocess_data(raw_data)
        

        df = df[df['main_post_clean'].str.len() > 10].reset_index(drop=True)


        df.to_csv(OUTPUT_FILE_CSV, index=False)
        
        print("\nPré-processamento concluído.")
        print(f"DataFrame com {len(df)} propostas salvas em '{OUTPUT_FILE_CSV}'.")
        print("Pronto para a análise com LLMs (Passo 4).")
