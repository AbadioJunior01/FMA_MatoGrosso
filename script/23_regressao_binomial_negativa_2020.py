from pathlib import Path
import numpy as np
import pandas as pd
import xarray as xr
import statsmodels.api as sm
import statsmodels.formula.api as smf

# ============================================================
# CONFIGURAÇÃO
# ============================================================

ARQ_FMA = Path("dados_processados/fma/ano_2020/fma_mt_2020.nc")
ARQ_FOCOS = Path("dados_processados/integrado/focos_com_fma_2020.parquet")

PASTA_SAIDA = Path("resultados/estatisticas/fma_focos_2020")
PASTA_SAIDA.mkdir(parents=True, exist_ok=True)

SAIDA_NB = PASTA_SAIDA / "regressao_binomial_negativa_2020.csv"
SAIDA_IRR = PASTA_SAIDA / "razao_taxas_binomial_negativa_2020.csv"
SAIDA_MODELO = PASTA_SAIDA / "resumo_modelo_binomial_negativa_2020.txt"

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

print("\nTabela FMA+:")
print(fma_df.shape)

# ============================================================
# ABRIR FOCOS CRUZADOS
# ============================================================

print("\nAbrindo focos de calor cruzados com FMA+...")
focos = pd.read_parquet(ARQ_FOCOS)

focos["data_dia"] = pd.to_datetime(focos["data_dia"]).dt.floor("D")
focos["lat_era5"] = focos["lat_era5"].astype("float32")
focos["lon_era5"] = focos["lon_era5"].astype("float32")

print("\nFocos carregados:")
print(focos.shape)

# ============================================================
# CONTAGEM DE FOCOS POR CÉLULA/DIA
# ============================================================

print("\nContando focos por célula/dia...")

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

# ============================================================
# BASE COMPLETA
# ============================================================

print("\nUnindo FMA+ com contagem de focos...")

base = fma_df.merge(
    contagem_focos,
    on=["data_dia", "latitude", "longitude"],
    how="left"
)

base["n_focos"] = base["n_focos"].fillna(0).astype("int16")

print("\nBase integrada:")
print(base.shape)

# ============================================================
# BASE AGRUPADA PARA MODELAGEM
# ============================================================

print("\nAgrupando por mês e classe da FMA+...")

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
print(modelo_df)

# ============================================================
# MODELO BINOMIAL NEGATIVO
# ============================================================

print("\nAjustando regressão binomial negativa...")

modelo_nb = smf.glm(
    formula="n_focos ~ C(classe_fma) + C(mes)",
    data=modelo_df,
    family=sm.families.NegativeBinomial(alpha=1.0),
    offset=modelo_df["offset"]
).fit()

print("\nResumo do modelo binomial negativo:")
print(modelo_nb.summary())

# ============================================================
# SALVAR COEFICIENTES
# ============================================================

coef = modelo_nb.summary2().tables[1].reset_index()
coef = coef.rename(columns={"index": "variavel"})
coef.to_csv(SAIDA_NB, index=False, encoding="utf-8-sig")

# ============================================================
# RAZÃO DE TAXAS — EXP(COEF)
# ============================================================

irr = coef.copy()

irr["razao_taxas"] = np.exp(irr["Coef."])
irr["ic_2_5"] = np.exp(irr["[0.025"])
irr["ic_97_5"] = np.exp(irr["0.975]"])

irr.to_csv(SAIDA_IRR, index=False, encoding="utf-8-sig")

print("\nRazão de taxas estimada:")
print(irr[["variavel", "Coef.", "razao_taxas", "ic_2_5", "ic_97_5", "P>|z|"]])

# ============================================================
# VERIFICAÇÃO DE DISPERSÃO
# ============================================================

dispersao = modelo_nb.deviance / modelo_nb.df_resid

print("\nIndicador de dispersão do modelo binomial negativo:")
print(dispersao)

# ============================================================
# SALVAR RESUMO TEXTUAL
# ============================================================

with open(SAIDA_MODELO, "w", encoding="utf-8") as f:
    f.write(str(modelo_nb.summary()))
    f.write("\n\n")
    f.write("Indicador de dispersão:\n")
    f.write(str(dispersao))
    f.write("\n\n")
    f.write("Razão de taxas:\n")
    f.write(str(irr[["variavel", "Coef.", "razao_taxas", "ic_2_5", "ic_97_5", "P>|z|"]]))

print("\nArquivos salvos:")
print(SAIDA_NB)
print(SAIDA_IRR)
print(SAIDA_MODELO)

ds.close()

print("\nProcesso concluído.")