from pathlib import Path
import zipfile
import numpy as np
import xarray as xr

# ============================================================
# CONFIGURAÇÃO
# ============================================================

ANO = "2020"

PASTA_BRUTA = Path("dados_brutos/era5_land/ano_2020")
PASTA_MEDIA = PASTA_BRUTA / "media_diaria"
PASTA_PREC = PASTA_BRUTA / "precipitacao_horaria"

PASTA_PROCESSADA = Path("dados_processados/era5_land/ano_2020")
PASTA_PROCESSADA.mkdir(parents=True, exist_ok=True)

MESES = [f"{m:02d}" for m in range(1, 13)]

# ============================================================
# FUNÇÃO PARA EXTRAIR ZIP
# ============================================================

def extrair_zip(zip_path: Path) -> Path:
    pasta_destino = zip_path.parent / zip_path.stem
    pasta_destino.mkdir(parents=True, exist_ok=True)

    arquivos_nc = list(pasta_destino.rglob("*.nc"))

    if arquivos_nc:
        print(f"Arquivos já extraídos em: {pasta_destino}")
        return pasta_destino

    print(f"Extraindo: {zip_path.name}")

    with zipfile.ZipFile(zip_path, "r") as zip_ref:
        zip_ref.extractall(pasta_destino)

    return pasta_destino


# ============================================================
# PROCESSAR CADA MÊS
# ============================================================

datasets_mensais = []

for mes in MESES:
    print("\n" + "=" * 70)
    print(f"PROCESSANDO {ANO}-{mes}")
    print("=" * 70)

    zip_media = PASTA_MEDIA / f"era5_land_media_diaria_mt_{ANO}_{mes}.zip"
    zip_prec = PASTA_PREC / f"era5_land_precipitacao_horaria_mt_{ANO}_{mes}.zip"

    if not zip_media.exists():
        print(f"Arquivo de médias não encontrado: {zip_media}")
        continue

    if not zip_prec.exists():
        print(f"Arquivo de precipitação não encontrado: {zip_prec}")
        continue

    pasta_media_extraida = extrair_zip(zip_media)
    pasta_prec_extraida = extrair_zip(zip_prec)

    arq_t2m = list(pasta_media_extraida.rglob("2m_temperature_0_daily-mean.nc"))[0]
    arq_d2m = list(pasta_media_extraida.rglob("2m_dewpoint_temperature_0_daily-mean.nc"))[0]
    arq_u10 = list(pasta_media_extraida.rglob("10m_u_component_of_wind_0_daily-mean.nc"))[0]
    arq_v10 = list(pasta_media_extraida.rglob("10m_v_component_of_wind_0_daily-mean.nc"))[0]
    arq_tp = list(pasta_prec_extraida.rglob("*.nc"))[0]

    ds_t2m = xr.open_dataset(arq_t2m)
    ds_d2m = xr.open_dataset(arq_d2m)
    ds_u10 = xr.open_dataset(arq_u10)
    ds_v10 = xr.open_dataset(arq_v10)
    ds_tp = xr.open_dataset(arq_tp)

    # Temperatura em °C
    t2m_c = ds_t2m["t2m"] - 273.15
    d2m_c = ds_d2m["d2m"] - 273.15

    # Velocidade do vento
    vento = np.sqrt(ds_u10["u10"] ** 2 + ds_v10["v10"] ** 2)

    # Umidade relativa pela aproximação de Magnus
    e_td = 6.112 * np.exp((17.67 * d2m_c) / (d2m_c + 243.5))
    es_t = 6.112 * np.exp((17.67 * t2m_c) / (t2m_c + 243.5))
    ur = 100 * (e_td / es_t)
    ur = ur.clip(min=0, max=100)

    # Precipitação diária
    # A variável tp é acumulada; usamos o maior valor diário e convertemos m para mm
    prec_diaria_mm = ds_tp["tp"].resample(valid_time="1D").max() * 1000

    ds_mes = xr.Dataset(
        {
            "temperatura_c": t2m_c,
            "ponto_orvalho_c": d2m_c,
            "umidade_relativa": ur,
            "vento_ms": vento,
            "precipitacao_mm": prec_diaria_mm,
        }
    )

    ds_mes["temperatura_c"].attrs["units"] = "degC"
    ds_mes["ponto_orvalho_c"].attrs["units"] = "degC"
    ds_mes["umidade_relativa"].attrs["units"] = "%"
    ds_mes["vento_ms"].attrs["units"] = "m s-1"
    ds_mes["precipitacao_mm"].attrs["units"] = "mm dia-1"

    datasets_mensais.append(ds_mes)

    ds_t2m.close()
    ds_d2m.close()
    ds_u10.close()
    ds_v10.close()
    ds_tp.close()

# ============================================================
# UNIR TODOS OS MESES
# ============================================================

print("\nUnindo meses processados...")

ds_ano = xr.concat(datasets_mensais, dim="valid_time")

# Ordenar por data, por segurança
ds_ano = ds_ano.sortby("valid_time")

saida = PASTA_PROCESSADA / f"era5_variaveis_meteorologicas_mt_{ANO}.nc"
ds_ano.to_netcdf(saida)

print("\nArquivo anual processado salvo em:")
print(saida)

# ============================================================
# RESUMO ESTATÍSTICO
# ============================================================

print("\nResumo das variáveis calculadas para 2020:")

for var in ds_ano.data_vars:
    print("\n", var)
    print("Mínimo:", float(ds_ano[var].min()))
    print("Médio :", float(ds_ano[var].mean()))
    print("Máximo:", float(ds_ano[var].max()))

print("\nProcessamento anual concluído.")