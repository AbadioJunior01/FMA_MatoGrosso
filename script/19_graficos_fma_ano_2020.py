from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

# ============================================================
# CONFIGURAÇÃO
# ============================================================

ARQ_RESUMO = Path("dados_processados/fma/ano_2020/resumo_fma_mt_2020.csv")
ARQ_CLASSES = Path("dados_processados/fma/ano_2020/classes_fma_mt_2020.csv")

PASTA_GRAFICOS = Path("resultados/graficos/fma_ano_2020")
PASTA_GRAFICOS.mkdir(parents=True, exist_ok=True)

# ============================================================
# LEITURA DOS DADOS
# ============================================================

resumo = pd.read_csv(ARQ_RESUMO)
classes = pd.read_csv(ARQ_CLASSES)

nomes_meses = {
    1: "Jan", 2: "Fev", 3: "Mar", 4: "Abr",
    5: "Mai", 6: "Jun", 7: "Jul", 8: "Ago",
    9: "Set", 10: "Out", 11: "Nov", 12: "Dez"
}

resumo["mes_nome"] = resumo["mes"].map(nomes_meses)

print("\nResumo mensal lido:")
print(resumo)

print("\nClasses lidas:")
print(classes)

# ============================================================
# 1. FMA+ MÉDIA MENSAL
# ============================================================

plt.figure(figsize=(10, 6))
plt.plot(resumo["mes_nome"], resumo["fma_media"], marker="o")
plt.title("FMA+ média mensal em Mato Grosso — 2020")
plt.xlabel("Mês")
plt.ylabel("FMA+ média")
plt.grid(True, alpha=0.3)
plt.tight_layout()
plt.savefig(PASTA_GRAFICOS / "fma_media_mensal_2020.png", dpi=300)
plt.close()

# ============================================================
# 2. FMA+ MÁXIMA MENSAL
# ============================================================

plt.figure(figsize=(10, 6))
plt.plot(resumo["mes_nome"], resumo["fma_max"], marker="o")
plt.title("FMA+ máxima mensal em Mato Grosso — 2020")
plt.xlabel("Mês")
plt.ylabel("FMA+ máxima")
plt.grid(True, alpha=0.3)
plt.tight_layout()
plt.savefig(PASTA_GRAFICOS / "fma_maxima_mensal_2020.png", dpi=300)
plt.close()

# ============================================================
# 3. UMIDADE RELATIVA MÉDIA MENSAL
# ============================================================

plt.figure(figsize=(10, 6))
plt.plot(resumo["mes_nome"], resumo["ur_media"], marker="o")
plt.title("Umidade relativa média mensal em Mato Grosso — 2020")
plt.xlabel("Mês")
plt.ylabel("Umidade relativa média (%)")
plt.grid(True, alpha=0.3)
plt.tight_layout()
plt.savefig(PASTA_GRAFICOS / "umidade_relativa_media_mensal_2020.png", dpi=300)
plt.close()

# ============================================================
# 4. PRECIPITAÇÃO MÉDIA MENSAL
# ============================================================

plt.figure(figsize=(10, 6))
plt.bar(resumo["mes_nome"], resumo["precipitacao_media_mm"])
plt.title("Precipitação média diária mensal em Mato Grosso — 2020")
plt.xlabel("Mês")
plt.ylabel("Precipitação média diária (mm)")
plt.tight_layout()
plt.savefig(PASTA_GRAFICOS / "precipitacao_media_mensal_2020.png", dpi=300)
plt.close()

# ============================================================
# 5. VENTO MÉDIO MENSAL
# ============================================================

plt.figure(figsize=(10, 6))
plt.plot(resumo["mes_nome"], resumo["vento_media_ms"], marker="o")
plt.title("Velocidade média do vento mensal em Mato Grosso — 2020")
plt.xlabel("Mês")
plt.ylabel("Vento médio (m/s)")
plt.grid(True, alpha=0.3)
plt.tight_layout()
plt.savefig(PASTA_GRAFICOS / "vento_medio_mensal_2020.png", dpi=300)
plt.close()

# ============================================================
# 6. DISTRIBUIÇÃO GERAL DAS CLASSES DA FMA+
# ============================================================

plt.figure(figsize=(9, 6))
plt.bar(classes["grau_perigo"], classes["percentual"])
plt.title("Distribuição das classes de perigo da FMA+ em Mato Grosso — 2020")
plt.xlabel("Classe de perigo")
plt.ylabel("Percentual de células/dias (%)")
plt.xticks(rotation=30)
plt.tight_layout()
plt.savefig(PASTA_GRAFICOS / "classes_fma_2020.png", dpi=300)
plt.close()

# ============================================================
# FINALIZAÇÃO
# ============================================================

print("\nGráficos gerados em:")
print(PASTA_GRAFICOS)

print("\nArquivos:")
for arq in PASTA_GRAFICOS.glob("*.png"):
    print("-", arq.name)

print("\nProcesso concluído.")