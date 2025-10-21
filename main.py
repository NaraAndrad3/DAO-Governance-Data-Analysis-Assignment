import pandas as pd


dados_processados = pd.read_csv('compound_dao_final_results.csv')
# save_processed_data(dados_processados, "compound_dao_processed.csv")

print(f"Dados processados: {len(dados_processados)} propostas.")

print(dados_processados.head())


