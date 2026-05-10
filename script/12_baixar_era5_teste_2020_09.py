from pathlib import Path
import cdsapi

# ============================================================
# CONFIGURAÇÃO
# ============================================================

PASTA_SAIDA = Path("dados_brutos/era5_land/teste_2020")
PASTA_SAIDA.mkdir(parents=True, exist_ok=True)

# Área aproximada de Mato Grosso com margem
# Formato Copernicus: [Norte, Oeste, Sul, Leste]
AREA_MT = [-7.0, -62.0, -19.0, -50.0]

ANO = "2020"
MES = "09"

DIAS = [f"{d:02d}" for d in range(1, 31)]
HORAS = [f"{h:02d}:00" for h in range(0, 24)]

client = cdsapi.Client()

# ============================================================
# 1. VARIÁVEIS COM MÉDIA DIÁRIA
# Temperatura, ponto de orvalho e vento
# ============================================================

arquivo_media = PASTA_SAIDA / f"era5_land_media_diaria_mt_{ANO}_{MES}.zip"

if arquivo_media.exists():
    print(f"\nArquivo já existe, pulando: {arquivo_media}")
else:
    print(f"\nBaixando variáveis de média diária para {ANO}-{MES}...")

    client.retrieve(
        "derived-era5-land-daily-statistics",
        {
            "variable": [
                "2m_temperature",
                "2m_dewpoint_temperature",
                "10m_u_component_of_wind",
                "10m_v_component_of_wind",
            ],
            "year": ANO,
            "month": [MES],
            "day": DIAS,
            "daily_statistic": "daily_mean",
            "time_zone": "UTC-04:00",
            "frequency": "1_hourly",
            "area": AREA_MT,
            "data_format": "netcdf",
            "download_format": "zip",
        },
        str(arquivo_media),
    )

    print(f"Arquivo salvo: {arquivo_media}")

# ============================================================
# 2. PRECIPITAÇÃO HORÁRIA
# ============================================================

arquivo_prec = PASTA_SAIDA / f"era5_land_precipitacao_horaria_mt_{ANO}_{MES}.zip"

if arquivo_prec.exists():
    print(f"\nArquivo já existe, pulando: {arquivo_prec}")
else:
    print(f"\nBaixando precipitação horária para {ANO}-{MES}...")

    client.retrieve(
        "reanalysis-era5-land",
        {
            "variable": ["total_precipitation"],
            "year": ANO,
            "month": [MES],
            "day": DIAS,
            "time": HORAS,
            "area": AREA_MT,
            "data_format": "netcdf",
            "download_format": "zip",
        },
        str(arquivo_prec),
    )