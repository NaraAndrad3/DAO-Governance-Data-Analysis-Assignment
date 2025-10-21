import pandas as pd
import numpy as np


LLM_OUTPUT_CSV = "filtro_amostra.csv"

MANUAL_EXCEL_FILE = "rotulo_manual.xlsx" 

MANUAL_COLUMNS_TO_LOAD = [
    'proposal_id', 
    'Sentiment Manual', 
    'Importance Manual', 
    'Category Manual'  
]

try:

    df_llm_full = pd.read_csv(LLM_OUTPUT_CSV)
except FileNotFoundError:
    print(f"ERRO: O arquivo de resultados do LLM '{LLM_OUTPUT_CSV}' não foi encontrado.")
    exit()


np.random.seed(42) 
sample_ids = np.random.choice(df_llm_full['proposal_id'], size=20, replace=False)
llm_output_df = df_llm_full[df_llm_full['proposal_id'].isin(sample_ids)].sort_values(by='proposal_id')

try:

    gold_standard_df = pd.read_excel(MANUAL_EXCEL_FILE, usecols=MANUAL_COLUMNS_TO_LOAD)
    gold_standard_df = gold_standard_df.rename(columns={
        'Sentiment Manual': 'sentiment_Manual',
        'Importance Manual': 'importance_level_Manual',
        'Category Manual': 'category_Manual',
      
    })

except FileNotFoundError:
    print(f"ERRO: O arquivo manual '{MANUAL_EXCEL_FILE}' não foi encontrado.")
    print("Verifique o nome e a extensão do arquivo.")
    exit()


llm_cols_for_merge = ['proposal_id', 'sentiment', 'importance_level', 'category']
comparison_df = pd.merge(
    llm_output_df[llm_cols_for_merge], 
    gold_standard_df, 
    on='proposal_id', 
    how='inner'
)


comparison_df = comparison_df.rename(columns={
    'sentiment': 'sentiment_LLM',
    'importance_level': 'importance_level_LLM',
    'category': 'category_LLM',
    
})

classification_fields = ['sentiment', 'importance_level', 'category']
accuracies = {}
total_count = len(comparison_df)

print(f"\n--- Acurácia do LLM (Baseada em {total_count} Propostas do Gold Standard) ---")

for field in classification_fields:
    col_llm = f'{field}_LLM'
    col_manual = f'{field}_Manual'

    comparison_df[col_llm] = comparison_df[col_llm].astype(str).str.lower().str.strip()
    comparison_df[col_manual] = comparison_df[col_manual].astype(str).str.lower().str.strip()

    correct_count = (comparison_df[col_llm] == comparison_df[col_manual]).sum()
    accuracy = correct_count / total_count
    
    accuracies[field] = accuracy
    print(f"Acurácia para {field.capitalize():<18}: {accuracy:.2f} ({correct_count}/{total_count} corretos)")

comparison_df.to_csv('final_comparison_results.csv', index=False)

print("\nAnálise de Acurácia concluída.")
