from pathlib import Path
import zipfile
import numpy as np
import xarray as xr

# ============================================================
# CONFIGURAÇÃO
# ============================================================

ANO = "2020"
MES = "09"

PASTA_TESTE = Path("dados_brutos/era5_land/teste_2020")
PASTA_PROCESSADA = Path("dados_processados/era5_land/teste_2020")
PASTA_PROCESSADA.mkdir(parents=True, exist_ok=True)

ZIP_MEDIA = PASTA_TESTE / f"era5_land_media_diaria_mt_{ANO}_{MES}.zip"
ZIP_PREC = PASTA_TESTE / f"era5_land_precipitacao_horaria_mt_{ANO}_{MES}.zip"

PASTA_MEDIA = PASTA_TESTE / ZIP_MEDIA.stem
PASTA_PREC = PASTA_TESTE / ZIP_PREC.stem

# ============================================================
# EXTRAÇÃO
# ============================================================

def extrair_zip(zip_path, pasta_destino):
    pasta_destino.mkdir(parents=True, exist_ok=True)

    arquivos_nc = list(pasta_destino.rglob("*.nc"))
    if arquivos_nc:
        print(f"Arquivos já extraídos em: {pasta_destino}")
        return

    print(f"Extraindo: {zip_path.name}")
    with zipfile.ZipFile(zip_path, "r") as zip_ref:
        zip_ref.extractall(pasta_destino)

extrair_zip(ZIP_MEDIA, PASTA_MEDIA)
extrair_zip(ZIP_PREC, PASTA_PREC)

# ============================================================
# LOCALIZAR ARQUIVOS
# ============================================================

arq_t2m = list(PASTA_MEDIA.rglob("2m_temperature_0_daily-mean.nc"))[0]
arq_d2m = list(PASTA_MEDIA.rglob("2m_dewpoint_temperature_0_daily-mean.nc"))[0]
arq_u10 = list(PASTA_MEDIA.rglob("10m_u_component_of_wind_0_daily-mean.nc"))[0]
arq_v10 = list(PASTA_MEDIA.rglob("10m_v_component_of_wind_0_daily-mean.nc"))[0]
arq_tp = list(PASTA_PREC.rglob("*.nc"))[0]

print("\nArquivos localizados:")
print("t2m:", arq_t2m)
print("d2m:", arq_d2m)
print("u10:", arq_u10)
print("v10:", arq_v10)
print("tp :", arq_tp)

# ============================================================
# ABRIR DATASETS
# ============================================================

ds_t2m = xr.open_dataset(arq_t2m)
ds_d2m = xr.open_dataset(arq_d2m)
ds_u10 = xr.open_dataset(arq_u10)
ds_v10 = xr.open_dataset(arq_v10)
ds_tp = xr.open_dataset(arq_tp)

# ============================================================
# CÁLCULOS
# ============================================================

t2m_c = ds_t2m["t2m"] - 273.15
d2m_c = ds_d2m["d2m"] - 273.15

vento = np.sqrt(ds_u10["u10"] ** 2 + ds_v10["v10"] ** 2)

e_td = 6.112 * np.exp((17.67 * d2m_c) / (d2m_c + 243.5))
es_t = 6.112 * np.exp((17.67 * t2m_c) / (t2m_c + 243.5))
ur = 100 * (e_td / es_t)
ur = ur.clip(min=0, max=100)

# Precipitação acumulada diária:
# tp é acumulada; usa-se o máximo diário e converte de m para mm
prec_diaria_mm = ds_tp["tp"].resample(valid_time="1D").max() * 1000

# ============================================================
# DATASET FINAL
# ============================================================

ds_final = xr.Dataset(
    {
        "temperatura_c": t2m_c,
        "ponto_orvalho_c": d2m_c,
        "umidade_relativa": ur,
        "vento_ms": vento,
        "precipitacao_mm": prec_diaria_mm,
    }
)

ds_final["temperatura_c"].attrs["units"] = "degC"
ds_final["ponto_orvalho_c"].attrs["units"] = "degC"
ds_final["umidade_relativa"].attrs["units"] = "%"
ds_final["vento_ms"].attrs["units"] = "m s-1"
ds_final["precipitacao_mm"].attrs["units"] = "mm dia-1"

saida_nc = PASTA_PROCESSADA / f"era5_variaveis_meteorologicas_mt_{ANO}_{MES}.nc"
ds_final.to_netcdf(saida_nc)

print("\nArquivo processado salvo em:")
print(saida_nc)

print("\nResumo das variáveis calculadas:")
for var in ds_final.data_vars:
    print("\n", var)
    print("Mínimo:", float(ds_final[var].min()))
    print("Médio :", float(ds_final[var].mean()))
    print("Máximo:", float(ds_final[var].max()))

print("\nProcessamento concluído.")