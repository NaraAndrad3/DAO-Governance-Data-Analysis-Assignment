import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import os

OUTPUT_CSV = "compound_dao_final_results.csv"
PLOTS_DIR = "report_plots"


if not os.path.exists(PLOTS_DIR):
    os.makedirs(PLOTS_DIR)

try:
    df = pd.read_csv(OUTPUT_CSV)
    print(f"Total de Propostas Analisadas: {len(df)}")
except FileNotFoundError:
    print(f"ERRO: Arquivo {OUTPUT_CSV} não encontrado. Certifique-se de que o Passo 4 foi concluído.")
    exit()


plt.figure(figsize=(12, 7))
sns.countplot(y='category', data=df, 
              order=df['category'].value_counts().index, 
              palette='plasma')
plt.title('Distribuição de Frequência de Propostas por Categoria (N=200)', fontsize=14)
plt.xlabel('Contagem de Propostas', fontsize=12)
plt.ylabel('Categoria de Governança', fontsize=12)
plt.tight_layout()
plt.savefig(os.path.join(PLOTS_DIR, 'category_frequency.png'))
print(f"Gráfico de Frequência de Categorias salvo em {PLOTS_DIR}/category_frequency.png")



plt.figure(figsize=(8, 6))
sns.countplot(x='sentiment', data=df, 
              order=['positive', 'neutral', 'negative'], 
              palette=['#4CAF50', '#FFC107', '#F44336'])
plt.title('Distribuição de Sentimento das Discussões Comunitárias', fontsize=14)
plt.xlabel('Sentimento', fontsize=12)
plt.ylabel('Contagem de Propostas', fontsize=12)
plt.tight_layout()
plt.savefig(os.path.join(PLOTS_DIR, 'sentiment_distribution.png'))
print(f"Gráfico de Distribuição de Sentimento salvo em {PLOTS_DIR}/sentiment_distribution.png")



engagement_summary = df.groupby('category')['replies_count'].mean().sort_values(ascending=False)

print("\n--- Estatísticas de Engajamento ---")
print("Top 5 Categorias por Engajamento Médio (Réplicas):\n", engagement_summary.head(5).round(1))
print("\nBottom 5 Categorias por Engajamento Médio (Réplicas):\n", engagement_summary.tail(5).round(1))


print("\n--- Tabela de Correlação: Sentimento vs. Nível de Importância ---")
correlation_table = pd.crosstab(df['importance_level'], df['sentiment'], normalize='index') * 100
print(correlation_table.round(1))


top_interest_counts = df['top_interest'].value_counts().head(3)
print("\n--- Top 3 Interesses da Comunidade ---\n", top_interest_counts)


report_sample = df[['proposal_id', 'title', 'summary', 'keywords', 'sentiment', 'importance_level', 'top_interest', 'category']].head(5)
print("\n--- Amostra de Tabela de Resultados para o Relatório ---\n", report_sample.to_markdown(index=False))
