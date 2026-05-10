from pathlib import Path
import numpy as np
import xarray as xr
import pandas as pd
import matplotlib.pyplot as plt

# ============================================================
# CONFIGURAÇÃO
# ============================================================

ARQ_JAN = Path("dados_processados/fma/teste_2020/fma_mt_2020_01.nc")
ARQ_SET = Path("dados_processados/fma/teste_2020/fma_mt_2020_09.nc")

PASTA_GRAFICOS = Path("resultados/graficos/fma_teste_2020")
PASTA_GRAFICOS.mkdir(parents=True, exist_ok=True)

# ============================================================
# ABRIR DADOS
# ============================================================

ds_jan = xr.open_dataset(ARQ_JAN)
ds_set = xr.open_dataset(ARQ_SET)

classes_nome = {
    0: "Nulo",
    1: "Pequeno",
    2: "Médio",
    3: "Alto",
    4: "Muito alto"
}

# ============================================================
# FUNÇÃO PARA RESUMIR CLASSES
# ============================================================

def resumo_classes(ds, mes_nome):
    valores, contagens = np.unique(ds["classe_fma"].values, return_counts=True)

    tabela = pd.DataFrame({
        "classe": valores.astype(int),
        "n": contagens
    })

    tabela["grau"] = tabela["classe"].map(classes_nome)
    tabela["mes"] = mes_nome
    tabela["percentual"] = tabela["n"] / tabela["n"].sum() * 100

    return tabela

tab_jan = resumo_classes(ds_jan, "Janeiro")
tab_set = resumo_classes(ds_set, "Setembro")

tabela = pd.concat([tab_jan, tab_set], ignore_index=True)

# Garantir ordem das classes
ordem = ["Nulo", "Pequeno", "Médio", "Alto", "Muito alto"]
tabela["grau"] = pd.Categorical(tabela["grau"], categories=ordem, ordered=True)
tabela = tabela.sort_values(["mes", "grau"])

print("\nDistribuição percentual das classes:")
print(tabela)

# Salvar tabela
tabela.to_csv(
    PASTA_GRAFICOS / "comparacao_classes_fma_janeiro_setembro_2020.csv",
    index=False,
    encoding="utf-8-sig"
)

# ============================================================
# GRÁFICO COMPARATIVO
# ============================================================

pivot = tabela.pivot(index="grau", columns="mes", values="percentual").loc[ordem]

plt.figure(figsize=(10, 6))

x = np.arange(len(ordem))
largura = 0.35

plt.bar(x - largura/2, pivot["Janeiro"], largura, label="Janeiro")
plt.bar(x + largura/2, pivot["Setembro"], largura, label="Setembro")

plt.xticks(x, ordem)
plt.ylabel("Percentual de células/dias (%)")
plt.xlabel("Classe de perigo da FMA+")
plt.title("Comparação das classes de perigo da FMA+ em janeiro e setembro de 2020")
plt.legend()
plt.tight_layout()

saida = PASTA_GRAFICOS / "comparacao_fma_janeiro_setembro_2020.png"
plt.savefig(saida, dpi=300)
plt.close()

print("\nGráfico salvo em:")
print(saida)

# ============================================================
# RESUMO NUMÉRICO DA FMA+
# ============================================================

resumo = pd.DataFrame({
    "mes": ["Janeiro", "Setembro"],
    "fma_min": [
        float(ds_jan["fma_plus"].min()),
        float(ds_set["fma_plus"].min())
    ],
    "fma_media": [
        float(ds_jan["fma_plus"].mean()),
        float(ds_set["fma_plus"].mean())
    ],
    "fma_max": [
        float(ds_jan["fma_plus"].max()),
        float(ds_set["fma_plus"].max())
    ],
    "ur_media": [
        float(ds_jan["umidade_relativa"].mean()),
        float(ds_set["umidade_relativa"].mean())
    ],
    "vento_media": [
        float(ds_jan["vento_ms"].mean()),
        float(ds_set["vento_ms"].mean())
    ],
    "prec_media": [
        float(ds_jan["precipitacao_mm"].mean()),
        float(ds_set["precipitacao_mm"].mean())
    ]
})

print("\nResumo comparativo:")
print(resumo)

resumo.to_csv(
    PASTA_GRAFICOS / "resumo_fma_janeiro_setembro_2020.csv",
    index=False,
    encoding="utf-8-sig"
)

ds_jan.close()
ds_set.close()

print("\nProcesso concluído.")