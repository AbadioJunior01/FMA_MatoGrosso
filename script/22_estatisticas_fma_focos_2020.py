from pathlib import Path
import numpy as np
import pandas as pd
import xarray as xr
from scipy.stats import spearmanr
import statsmodels.api as sm
import statsmodels.formula.api as smf

# ============================================================
# CONFIGURAÇÃO
# ============================================================

ARQ_FMA = Path("dados_processados/fma/ano_2020/fma_mt_2020.nc")
ARQ_FOCOS = Path("dados_processados/integrado/focos_com_fma_2020.parquet")

PASTA_SAIDA = Path("resultados/estatisticas/fma_focos_2020")
PASTA_SAIDA.mkdir(parents=True, exist_ok=True)

SAIDA_SPEARMAN_GERAL = PASTA_SAIDA / "spearman_geral_2020.csv"
SAIDA_SPEARMAN_MENSAL = PASTA_SAIDA / "spearman_mensal_2020.csv"
SAIDA_TAXA_CLASSE = PASTA_SAIDA / "taxa_focos_por_classe_fma_2020.csv"
SAIDA_POISSON = PASTA_SAIDA / "regressao_poisson_2020.csv"

nomes_classes = {
    0: "Nulo",
    1: "Pequeno",
    2: "Médio",
    3: "Alto",
    4: "Muito alto"
}

# ============================================================
# ABRIR FMA+
# ============================================================

print("\nAbrindo arquivo anual da FMA+...")
ds = xr.open_dataset(ARQ_FMA)

# Converter grade diária da FMA+ em tabela
# Cada linha = uma célula da grade em um dia
print("\nConvertendo FMA+ para tabela...")
fma_df = ds[["fma_plus", "classe_fma"]].to_dataframe().reset_index()

fma_df["data_dia"] = pd.to_datetime(fma_df["valid_time"]).dt.floor("D")
fma_df["mes"] = fma_df["data_dia"].dt.month
fma_df["classe_fma"] = fma_df["classe_fma"].astype(int)
fma_df["grau_perigo_fma"] = fma_df["classe_fma"].map(nomes_classes)

# Reduzir memória
fma_df["fma_plus"] = fma_df["fma_plus"].astype("float32")
fma_df["classe_fma"] = fma_df["classe_fma"].astype("int8")
fma_df["latitude"] = fma_df["latitude"].astype("float32")
fma_df["longitude"] = fma_df["longitude"].astype("float32")

print("\nTabela da FMA+ criada:")
print(fma_df.shape)
print(fma_df.head())

# ============================================================
# ABRIR FOCOS CRUZADOS COM FMA+
# ============================================================

print("\nAbrindo focos de calor cruzados com FMA+...")
focos = pd.read_parquet(ARQ_FOCOS)

focos["data_dia"] = pd.to_datetime(focos["data_dia"]).dt.floor("D")
focos["lat_era5"] = focos["lat_era5"].astype("float32")
focos["lon_era5"] = focos["lon_era5"].astype("float32")

print("\nFocos carregados:")
print(focos.shape)

# ============================================================
# CONTAGEM DE FOCOS POR CÉLULA E DIA
# ============================================================

print("\nContando focos por célula ERA5-Land e dia...")

contagem_focos = (
    focos.groupby(["data_dia", "lat_era5", "lon_era5"])
    .size()
    .reset_index(name="n_focos")
)

contagem_focos = contagem_focos.rename(
    columns={
        "lat_era5": "latitude",
        "lon_era5": "longitude"
    }
)

contagem_focos["latitude"] = contagem_focos["latitude"].astype("float32")
contagem_focos["longitude"] = contagem_focos["longitude"].astype("float32")

print("\nContagem de focos por célula/dia:")
print(contagem_focos.shape)
print(contagem_focos.head())

# ============================================================
# BASE COMPLETA: TODAS AS CÉLULAS/DIAS, INCLUINDO ZERO FOCOS
# ============================================================

print("\nUnindo FMA+ com contagem de focos...")

base = fma_df.merge(
    contagem_focos,
    on=["data_dia", "latitude", "longitude"],
    how="left"
)

base["n_focos"] = base["n_focos"].fillna(0).astype("int16")

print("\nBase integrada completa:")
print(base.shape)
print(base[["data_dia", "latitude", "longitude", "fma_plus", "classe_fma", "n_focos"]].head())

# ============================================================
# 1. CORRELAÇÃO DE SPEARMAN GERAL
# ============================================================

print("\nCalculando correlação de Spearman geral...")

rho, pvalor = spearmanr(base["fma_plus"], base["n_focos"])

spearman_geral = pd.DataFrame({
    "analise": ["FMA+ x número de focos por célula/dia"],
    "rho_spearman": [rho],
    "p_valor": [pvalor],
    "n_observacoes": [len(base)]
})

spearman_geral.to_csv(SAIDA_SPEARMAN_GERAL, index=False, encoding="utf-8-sig")

print("\nSpearman geral:")
print(spearman_geral)

# ============================================================
# 2. CORRELAÇÃO DE SPEARMAN POR MÊS
# ============================================================

print("\nCalculando Spearman mensal...")

resultados_mensais = []

for mes, grupo in base.groupby("mes"):
    rho_mes, p_mes = spearmanr(grupo["fma_plus"], grupo["n_focos"])

    resultados_mensais.append({
        "mes": mes,
        "rho_spearman": rho_mes,
        "p_valor": p_mes,
        "n_observacoes": len(grupo),
        "total_focos": grupo["n_focos"].sum(),
        "fma_media": grupo["fma_plus"].mean()
    })

spearman_mensal = pd.DataFrame(resultados_mensais)
spearman_mensal.to_csv(SAIDA_SPEARMAN_MENSAL, index=False, encoding="utf-8-sig")

print("\nSpearman mensal:")
print(spearman_mensal)

# ============================================================
# 3. TAXA DE FOCOS POR CLASSE DA FMA+
# ============================================================

print("\nCalculando taxa de focos por classe da FMA+...")

exposicao = (
    base.groupby(["classe_fma", "grau_perigo_fma"])
    .size()
    .reset_index(name="n_celulas_dias")
)

focos_classe = (
    base.groupby(["classe_fma", "grau_perigo_fma"])["n_focos"]
    .sum()
    .reset_index(name="n_focos")
)

taxa_classe = exposicao.merge(
    focos_classe,
    on=["classe_fma", "grau_perigo_fma"],
    how="left"
)

taxa_classe["taxa_focos_por_100mil_celulas_dias"] = (
    taxa_classe["n_focos"] / taxa_classe["n_celulas_dias"] * 100000
)

taxa_classe = taxa_classe.sort_values("classe_fma")
taxa_classe.to_csv(SAIDA_TAXA_CLASSE, index=False, encoding="utf-8-sig")

print("\nTaxa de focos por classe:")
print(taxa_classe)

# ============================================================
# 4. REGRESSÃO DE POISSON AGRUPADA POR MÊS E CLASSE
# ============================================================

print("\nPreparando base para regressão de Poisson...")

modelo_df = (
    base.groupby(["mes", "classe_fma", "grau_perigo_fma"])
    .agg(
        n_focos=("n_focos", "sum"),
        n_celulas_dias=("n_focos", "size"),
        fma_media=("fma_plus", "mean")
    )
    .reset_index()
)

modelo_df["offset"] = np.log(modelo_df["n_celulas_dias"])

print("\nBase do modelo:")
print(modelo_df.head())

print("\nAjustando regressão de Poisson...")

modelo = smf.glm(
    formula="n_focos ~ C(classe_fma) + C(mes)",
    data=modelo_df,
    family=sm.families.Poisson(),
    offset=modelo_df["offset"]
).fit()

print("\nResumo do modelo de Poisson:")
print(modelo.summary())

# Salvar coeficientes
coef = modelo.summary2().tables[1].reset_index()
coef = coef.rename(columns={"index": "variavel"})
coef.to_csv(SAIDA_POISSON, index=False, encoding="utf-8-sig")

# Verificação simples de superdispersão
superdispersao = modelo.deviance / modelo.df_resid

print("\nIndicador de superdispersão:")
print(superdispersao)

if superdispersao > 1.5:
    print("\nAtenção: há indício de superdispersão. Recomenda-se testar regressão binomial negativa.")
else:
    print("\nNão há indício forte de superdispersão pelo critério adotado.")

# ============================================================
# FINALIZAÇÃO
# ============================================================

print("\nArquivos salvos em:")
print(PASTA_SAIDA)

print("\nArquivos gerados:")
for arq in PASTA_SAIDA.glob("*.csv"):
    print("-", arq.name)

ds.close()

print("\nProcesso concluído.")