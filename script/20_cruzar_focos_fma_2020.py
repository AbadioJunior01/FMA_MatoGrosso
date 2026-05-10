from pathlib import Path
import numpy as np
import pandas as pd
import xarray as xr

# ============================================================
# CONFIGURAÇÃO
# ============================================================

ARQ_FOCOS = Path("dados_processados/focos_mt_2005_2023.parquet")
ARQ_FMA = Path("dados_processados/fma/ano_2020/fma_mt_2020.nc")

PASTA_SAIDA = Path("dados_processados/integrado")
PASTA_SAIDA.mkdir(parents=True, exist_ok=True)

SAIDA_PARQUET = PASTA_SAIDA / "focos_com_fma_2020.parquet"
SAIDA_CSV = PASTA_SAIDA / "focos_com_fma_2020.csv"

SAIDA_RESUMO_CLASSE = PASTA_SAIDA / "resumo_focos_por_classe_fma_2020.csv"
SAIDA_RESUMO_MES_CLASSE = PASTA_SAIDA / "resumo_focos_por_mes_classe_fma_2020.csv"
SAIDA_RESUMO_BIOMA_CLASSE = PASTA_SAIDA / "resumo_focos_por_bioma_classe_fma_2020.csv"

# ============================================================
# LEITURA DOS FOCOS
# ============================================================

print("\nLendo focos de calor...")
focos = pd.read_parquet(ARQ_FOCOS)

# Garantir data em formato datetime
focos["data_pas"] = pd.to_datetime(focos["data_pas"], errors="coerce")

# Filtrar somente 2020
focos_2020 = focos[focos["ano"] == 2020].copy()

# Criar data diária sem hora
focos_2020["data_dia"] = focos_2020["data_pas"].dt.floor("D")

print("\nFocos de calor em 2020:")
print(len(focos_2020))

print("\nPrimeiras linhas dos focos:")
print(focos_2020[["data_pas", "data_dia", "lat", "lon", "municipio", "bioma"]].head())

# ============================================================
# LEITURA DA FMA+
# ============================================================

print("\nAbrindo arquivo da FMA+ de 2020...")
ds = xr.open_dataset(ARQ_FMA)

print("\nDimensões da FMA+:")
print(ds.dims)

print("\nVariáveis disponíveis:")
print(list(ds.data_vars))

# ============================================================
# SELEÇÃO DA CÉLULA ERA5-LAND MAIS PRÓXIMA DE CADA FOCO
# ============================================================

print("\nAssociando cada foco à célula ERA5-Land mais próxima...")

datas = xr.DataArray(
    focos_2020["data_dia"].values.astype("datetime64[ns]"),
    dims="foco"
)

lats = xr.DataArray(
    focos_2020["lat"].values,
    dims="foco"
)

lons = xr.DataArray(
    focos_2020["lon"].values,
    dims="foco"
)

# Seleção vetorizada: pega, para cada foco, o valor na data e célula mais próxima
selecionado = ds.sel(
    valid_time=datas,
    latitude=lats,
    longitude=lons,
    method="nearest"
)

# ============================================================
# ADICIONAR VARIÁVEIS DA FMA+ AO DATAFRAME DOS FOCOS
# ============================================================

focos_2020["lat_era5"] = selecionado["latitude"].values
focos_2020["lon_era5"] = selecionado["longitude"].values

focos_2020["fma_plus"] = selecionado["fma_plus"].values
focos_2020["classe_fma"] = selecionado["classe_fma"].values.astype(int)
focos_2020["umidade_relativa"] = selecionado["umidade_relativa"].values
focos_2020["vento_ms"] = selecionado["vento_ms"].values
focos_2020["precipitacao_mm"] = selecionado["precipitacao_mm"].values

# Nome das classes
nomes_classes = {
    0: "Nulo",
    1: "Pequeno",
    2: "Médio",
    3: "Alto",
    4: "Muito alto"
}

focos_2020["grau_perigo_fma"] = focos_2020["classe_fma"].map(nomes_classes)

# Criar identificador da célula ERA5
focos_2020["celula_era5"] = (
    focos_2020["lat_era5"].round(2).astype(str)
    + "_"
    + focos_2020["lon_era5"].round(2).astype(str)
)

# ============================================================
# RESUMOS
# ============================================================

print("\nGerando resumos...")

resumo_classe = (
    focos_2020.groupby(["classe_fma", "grau_perigo_fma"])
    .size()
    .reset_index(name="n_focos")
    .sort_values("classe_fma")
)

resumo_classe["percentual"] = (
    resumo_classe["n_focos"] / resumo_classe["n_focos"].sum() * 100
)

resumo_mes_classe = (
    focos_2020.groupby(["mes", "classe_fma", "grau_perigo_fma"])
    .size()
    .reset_index(name="n_focos")
    .sort_values(["mes", "classe_fma"])
)

resumo_bioma_classe = (
    focos_2020.groupby(["bioma", "classe_fma", "grau_perigo_fma"])
    .size()
    .reset_index(name="n_focos")
    .sort_values(["bioma", "classe_fma"])
)

# ============================================================
# SALVAR RESULTADOS
# ============================================================

focos_2020.to_parquet(SAIDA_PARQUET, index=False)
focos_2020.to_csv(SAIDA_CSV, index=False, encoding="utf-8-sig")

resumo_classe.to_csv(SAIDA_RESUMO_CLASSE, index=False, encoding="utf-8-sig")
resumo_mes_classe.to_csv(SAIDA_RESUMO_MES_CLASSE, index=False, encoding="utf-8-sig")
resumo_bioma_classe.to_csv(SAIDA_RESUMO_BIOMA_CLASSE, index=False, encoding="utf-8-sig")

# ============================================================
# MOSTRAR RESULTADOS
# ============================================================

print("\n============================================================")
print("FOCOS DE CALOR POR CLASSE DA FMA+ — 2020")
print("============================================================")
print(resumo_classe)

print("\n============================================================")
print("FOCOS POR BIOMA E CLASSE DA FMA+ — 2020")
print("============================================================")
print(resumo_bioma_classe)

print("\nArquivos salvos em:")
print(PASTA_SAIDA)

ds.close()

print("\nProcesso concluído.")