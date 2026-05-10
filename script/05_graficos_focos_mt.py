from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

# ============================================================
# CONFIGURAÇÃO
# ============================================================

ARQUIVO = Path("dados_processados/focos_mt_2005_2023.parquet")

PASTA_GRAFICOS = Path("resultados/graficos")
PASTA_GRAFICOS.mkdir(parents=True, exist_ok=True)

print("\nLendo base processada de focos...")
focos = pd.read_parquet(ARQUIVO)

print("\nBase carregada com sucesso.")
print("Linhas:", len(focos))

# ============================================================
# TABELAS PARA GRÁFICOS
# ============================================================

focos_ano = (
    focos.groupby("ano")
    .size()
    .reset_index(name="n_focos")
    .sort_values("ano")
)

focos_mes = (
    focos.groupby("mes")
    .size()
    .reset_index(name="n_focos")
    .sort_values("mes")
)

focos_estacao = (
    focos.groupby("estacao")
    .size()
    .reset_index(name="n_focos")
    .sort_values("n_focos", ascending=False)
)

focos_bioma = (
    focos.groupby("bioma")
    .size()
    .reset_index(name="n_focos")
    .sort_values("n_focos", ascending=False)
)

focos_ano_bioma = (
    focos.groupby(["ano", "bioma"])
    .size()
    .reset_index(name="n_focos")
)

# ============================================================
# 1. GRÁFICO: FOCOS POR ANO
# ============================================================

plt.figure(figsize=(12, 6))
plt.bar(focos_ano["ano"], focos_ano["n_focos"])
plt.title("Número anual de focos de calor em Mato Grosso, 2005–2023")
plt.xlabel("Ano")
plt.ylabel("Número de focos de calor")
plt.xticks(focos_ano["ano"], rotation=45)
plt.tight_layout()
plt.savefig(PASTA_GRAFICOS / "focos_por_ano_2005_2023.png", dpi=300)
plt.close()

# ============================================================
# 2. GRÁFICO: FOCOS POR MÊS
# ============================================================

nomes_meses = {
    1: "Jan", 2: "Fev", 3: "Mar", 4: "Abr",
    5: "Mai", 6: "Jun", 7: "Jul", 8: "Ago",
    9: "Set", 10: "Out", 11: "Nov", 12: "Dez"
}

focos_mes["mes_nome"] = focos_mes["mes"].map(nomes_meses)

plt.figure(figsize=(10, 6))
plt.bar(focos_mes["mes_nome"], focos_mes["n_focos"])
plt.title("Distribuição mensal dos focos de calor em Mato Grosso, 2005–2023")
plt.xlabel("Mês")
plt.ylabel("Número de focos de calor")
plt.tight_layout()
plt.savefig(PASTA_GRAFICOS / "focos_por_mes_2005_2023.png", dpi=300)
plt.close()

# ============================================================
# 3. GRÁFICO: FOCOS POR ESTAÇÃO
# ============================================================

plt.figure(figsize=(8, 6))
plt.bar(focos_estacao["estacao"], focos_estacao["n_focos"])
plt.title("Focos de calor por estação em Mato Grosso, 2005–2023")
plt.xlabel("Estação")
plt.ylabel("Número de focos de calor")
plt.tight_layout()
plt.savefig(PASTA_GRAFICOS / "focos_por_estacao_2005_2023.png", dpi=300)
plt.close()

# ============================================================
# 4. GRÁFICO: FOCOS POR BIOMA
# ============================================================

plt.figure(figsize=(8, 6))
plt.bar(focos_bioma["bioma"], focos_bioma["n_focos"])
plt.title("Focos de calor por bioma em Mato Grosso, 2005–2023")
plt.xlabel("Bioma")
plt.ylabel("Número de focos de calor")
plt.tight_layout()
plt.savefig(PASTA_GRAFICOS / "focos_por_bioma_2005_2023.png", dpi=300)
plt.close()

# ============================================================
# 5. GRÁFICO: FOCOS POR ANO E BIOMA
# ============================================================

tabela_pivot = focos_ano_bioma.pivot(
    index="ano",
    columns="bioma",
    values="n_focos"
).fillna(0)

plt.figure(figsize=(12, 6))

for bioma in tabela_pivot.columns:
    plt.plot(tabela_pivot.index, tabela_pivot[bioma], marker="o", label=bioma)

plt.title("Série anual de focos de calor por bioma em Mato Grosso, 2005–2023")
plt.xlabel("Ano")
plt.ylabel("Número de focos de calor")
plt.xticks(tabela_pivot.index, rotation=45)
plt.legend(title="Bioma")
plt.tight_layout()
plt.savefig(PASTA_GRAFICOS / "focos_por_ano_bioma_2005_2023.png", dpi=300)
plt.close()

# ============================================================
# 6. GRÁFICO: PROPORÇÃO POR ESTAÇÃO
# ============================================================

total_focos = focos_estacao["n_focos"].sum()
focos_estacao["percentual"] = (focos_estacao["n_focos"] / total_focos) * 100

plt.figure(figsize=(8, 6))
plt.bar(focos_estacao["estacao"], focos_estacao["percentual"])
plt.title("Percentual de focos de calor por estação em Mato Grosso, 2005–2023")
plt.xlabel("Estação")
plt.ylabel("Percentual de focos de calor (%)")
plt.tight_layout()
plt.savefig(PASTA_GRAFICOS / "percentual_focos_por_estacao_2005_2023.png", dpi=300)
plt.close()

# ============================================================
# FINALIZAÇÃO
# ============================================================

print("\nGráficos gerados com sucesso em:")
print(PASTA_GRAFICOS)

print("\nArquivos gerados:")
for arquivo in PASTA_GRAFICOS.glob("*.png"):
    print("-", arquivo.name)

print("\nProcesso concluído.")