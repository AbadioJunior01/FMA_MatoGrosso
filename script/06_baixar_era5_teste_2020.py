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
MES = "01"

DIAS = [f"{d:02d}" for d in range(1, 32)]

client = cdsapi.Client()

# ============================================================
# 1. MÉDIA DIÁRIA — TEMPERATURA, PONTO DE ORVALHO E VENTO
# ============================================================

arquivo_media = PASTA_SAIDA / f"era5_land_media_diaria_mt_{ANO}_{MES}.zip"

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
        "format": "zip",
    },
    str(arquivo_media),
)

print(f"Arquivo salvo: {arquivo_media}")

# ============================================================
# 2. SOMA DIÁRIA — PRECIPITAÇÃO
# ============================================================

arquivo_prec = PASTA_SAIDA / f"era5_land_precipitacao_diaria_mt_{ANO}_{MES}.zip"

print(f"\nBaixando precipitação diária para {ANO}-{MES}...")

client.retrieve(
    "derived-era5-land-daily-statistics",
    {
        "variable": [
            "total_precipitation",
        ],
        "year": ANO,
        "month": [MES],
        "day": DIAS,
        "daily_statistic": "daily_sum",
        "time_zone": "UTC-04:00",
        "frequency": "1_hourly",
        "area": AREA_MT,
        "format": "zip",
    },
    str(arquivo_prec),
)

print(f"Arquivo salvo: {arquivo_prec}")

print("\nDownload de teste concluído.")