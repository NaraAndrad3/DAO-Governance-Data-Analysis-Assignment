import pandas as pd
import numpy as np

arquivo = "compound_dao_final_results.csv"
dados = pd.read_csv(arquivo)


# to selecionando 20 amostras aleatórias do dataset
amostra = np.random.choice(dados.index, size=20, replace=False)

print("Amostra de 20 propostas para revisão manual:\n")
print(dados.iloc[amostra])

# aqui to filtrando do dataset a resposta do llm para as propostas da amostra
filtro_amostra = dados[dados['proposal_id'].isin(
    dados.iloc[amostra]['proposal_id'])].sort_values(by='proposal_id')

filtro_amostra.to_csv("filtro_amostra.csv", index=False)


