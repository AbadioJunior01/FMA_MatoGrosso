from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

# ============================================================
# CONFIGURAÇÃO
# ============================================================

ARQ_CLASSE = Path("dados_processados/integrado/resumo_focos_por_classe_fma_2020.csv")
ARQ_MES_CLASSE = Path("dados_processados/integrado/resumo_focos_por_mes_classe_fma_2020.csv")
ARQ_BIOMA_CLASSE = Path("dados_processados/integrado/resumo_focos_por_bioma_classe_fma_2020.csv")
ARQ_FOCOS_FMA = Path("dados_processados/integrado/focos_com_fma_2020.parquet")

PASTA_GRAFICOS = Path("resultados/graficos/cruzamento_focos_fma_2020")
PASTA_GRAFICOS.mkdir(parents=True, exist_ok=True)

# Ordem das classes
ordem_classes = ["Nulo", "Pequeno", "Médio", "Alto", "Muito alto"]

nomes_meses = {
    1: "Jan", 2: "Fev", 3: "Mar", 4: "Abr",
    5: "Mai", 6: "Jun", 7: "Jul", 8: "Ago",
    9: "Set", 10: "Out", 11: "Nov", 12: "Dez"
}

# ============================================================
# LEITURA DOS DADOS
# ============================================================

print("\nLendo arquivos de resumo...")

classe = pd.read_csv(ARQ_CLASSE)
mes_classe = pd.read_csv(ARQ_MES_CLASSE)
bioma_classe = pd.read_csv(ARQ_BIOMA_CLASSE)
focos = pd.read_parquet(ARQ_FOCOS_FMA)

print("\nResumo por classe:")
print(classe)

print("\nResumo por bioma e classe:")
print(bioma_classe)

# Garantir ordem categórica
classe["grau_perigo_fma"] = pd.Categorical(
    classe["grau_perigo_fma"],
    categories=ordem_classes,
    ordered=True
)

mes_classe["grau_perigo_fma"] = pd.Categorical(
    mes_classe["grau_perigo_fma"],
    categories=ordem_classes,
    ordered=True
)

bioma_classe["grau_perigo_fma"] = pd.Categorical(
    bioma_classe["grau_perigo_fma"],
    categories=ordem_classes,
    ordered=True
)

# ============================================================
# 1. GRÁFICO — NÚMERO DE FOCOS POR CLASSE DA FMA+
# ============================================================

classe_plot = classe.sort_values("grau_perigo_fma")

plt.figure(figsize=(9, 6))
plt.bar(classe_plot["grau_perigo_fma"], classe_plot["n_focos"])
plt.title("Focos de calor por classe da FMA+ em Mato Grosso — 2020")
plt.xlabel("Classe de perigo da FMA+")
plt.ylabel("Número de focos de calor")
plt.xticks(rotation=30)
plt.tight_layout()

saida = PASTA_GRAFICOS / "focos_por_classe_fma_2020.png"
plt.savefig(saida, dpi=300)
plt.close()

# ============================================================
# 2. GRÁFICO — PERCENTUAL DE FOCOS POR CLASSE DA FMA+
# ============================================================

plt.figure(figsize=(9, 6))
plt.bar(classe_plot["grau_perigo_fma"], classe_plot["percentual"])
plt.title("Percentual de focos de calor por classe da FMA+ em Mato Grosso — 2020")
plt.xlabel("Classe de perigo da FMA+")
plt.ylabel("Percentual de focos de calor (%)")
plt.xticks(rotation=30)
plt.tight_layout()

saida = PASTA_GRAFICOS / "percentual_focos_por_classe_fma_2020.png"
plt.savefig(saida, dpi=300)
plt.close()

# ============================================================
# 3. GRÁFICO — FOCOS POR BIOMA E CLASSE DA FMA+
# ============================================================

pivot_bioma = bioma_classe.pivot_table(
    index="bioma",
    columns="grau_perigo_fma",
    values="n_focos",
    fill_value=0,
    observed=False
)

pivot_bioma = pivot_bioma[ordem_classes]

plt.figure(figsize=(11, 6))

x = np.arange(len(pivot_bioma.index))
largura = 0.15

for i, classe_nome in enumerate(ordem_classes):
    plt.bar(
        x + (i - 2) * largura,
        pivot_bioma[classe_nome],
        width=largura,
        label=classe_nome
    )

plt.xticks(x, pivot_bioma.index)
plt.title("Focos de calor por bioma e classe da FMA+ — 2020")
plt.xlabel("Bioma")
plt.ylabel("Número de focos de calor")
plt.legend(title="Classe FMA+")
plt.tight_layout()

saida = PASTA_GRAFICOS / "focos_por_bioma_classe_fma_2020.png"
plt.savefig(saida, dpi=300)
plt.close()

# ============================================================
# 4. GRÁFICO — PERCENTUAL POR BIOMA E CLASSE DA FMA+
# ============================================================

bioma_percentual = bioma_classe.copy()

total_bioma = (
    bioma_percentual.groupby("bioma")["n_focos"]
    .transform("sum")
)

bioma_percentual["percentual"] = (
    bioma_percentual["n_focos"] / total_bioma * 100
)

pivot_bioma_pct = bioma_percentual.pivot_table(
    index="bioma",
    columns="grau_perigo_fma",
    values="percentual",
    fill_value=0,
    observed=False
)

pivot_bioma_pct = pivot_bioma_pct[ordem_classes]

plt.figure(figsize=(11, 6))

x = np.arange(len(pivot_bioma_pct.index))
largura = 0.15

for i, classe_nome in enumerate(ordem_classes):
    plt.bar(
        x + (i - 2) * largura,
        pivot_bioma_pct[classe_nome],
        width=largura,
        label=classe_nome
    )

plt.xticks(x, pivot_bioma_pct.index)
plt.title("Percentual de focos por bioma e classe da FMA+ — 2020")
plt.xlabel("Bioma")
plt.ylabel("Percentual de focos de calor (%)")
plt.legend(title="Classe FMA+")
plt.tight_layout()

saida = PASTA_GRAFICOS / "percentual_focos_por_bioma_classe_fma_2020.png"
plt.savefig(saida, dpi=300)
plt.close()

# ============================================================
# 5. GRÁFICO — FOCOS POR MÊS E CLASSE DA FMA+
# ============================================================

mes_classe["mes_nome"] = mes_classe["mes"].map(nomes_meses)

pivot_mes = mes_classe.pivot_table(
    index="mes",
    columns="grau_perigo_fma",
    values="n_focos",
    fill_value=0,
    observed=False
)

pivot_mes = pivot_mes[ordem_classes]

plt.figure(figsize=(12, 6))

for classe_nome in ordem_classes:
    plt.plot(
        pivot_mes.index,
        pivot_mes[classe_nome],
        marker="o",
        label=classe_nome
    )

plt.xticks(list(nomes_meses.keys()), list(nomes_meses.values()))
plt.title("Focos de calor por mês e classe da FMA+ — 2020")
plt.xlabel("Mês")
plt.ylabel("Número de focos de calor")
plt.legend(title="Classe FMA+")
plt.grid(True, alpha=0.3)
plt.tight_layout()

saida = PASTA_GRAFICOS / "focos_por_mes_classe_fma_2020.png"
plt.savefig(saida, dpi=300)
plt.close()

# ============================================================
# 6. GRÁFICO — FMA+ DOS FOCOS AO LONGO DO ANO
# ============================================================

focos["data_pas"] = pd.to_datetime(focos["data_pas"], errors="coerce")
focos["data_dia"] = pd.to_datetime(focos["data_dia"], errors="coerce")

fma_focos_dia = (
    focos.groupby("data_dia")["fma_plus"]
    .mean()
    .reset_index(name="fma_media_dos_focos")
    .sort_values("data_dia")
)

plt.figure(figsize=(12, 6))
plt.plot(fma_focos_dia["data_dia"], fma_focos_dia["fma_media_dos_focos"])
plt.title("FMA+ média associada aos focos de calor ao longo de 2020")
plt.xlabel("Data")
plt.ylabel("FMA+ média nos locais dos focos")
plt.grid(True, alpha=0.3)
plt.tight_layout()

saida = PASTA_GRAFICOS / "fma_media_associada_aos_focos_2020.png"
plt.savefig(saida, dpi=300)
plt.close()

# ============================================================
# 7. TABELA SÍNTESE — ALTO + MUITO ALTO POR BIOMA
# ============================================================

alto_muito_alto = bioma_classe[
    bioma_classe["grau_perigo_fma"].isin(["Alto", "Muito alto"])
].copy()

total_por_bioma = (
    bioma_classe.groupby("bioma")["n_focos"]
    .sum()
    .reset_index(name="total_focos")
)

alto_muito_por_bioma = (
    alto_muito_alto.groupby("bioma")["n_focos"]
    .sum()
    .reset_index(name="focos_alto_muito_alto")
)

sintese_bioma = total_por_bioma.merge(
    alto_muito_por_bioma,
    on="bioma",
    how="left"
)

sintese_bioma["percentual_alto_muito_alto"] = (
    sintese_bioma["focos_alto_muito_alto"]
    / sintese_bioma["total_focos"]
    * 100
)

sintese_bioma.to_csv(
    PASTA_GRAFICOS / "sintese_alto_muito_alto_por_bioma_2020.csv",
    index=False,
    encoding="utf-8-sig"
)

print("\nSíntese Alto + Muito alto por bioma:")
print(sintese_bioma)

# ============================================================
# FINALIZAÇÃO
# ============================================================

print("\nGráficos gerados em:")
print(PASTA_GRAFICOS)

print("\nArquivos PNG gerados:")
for arq in PASTA_GRAFICOS.glob("*.png"):
    print("-", arq.name)

print("\nProcesso concluído.")