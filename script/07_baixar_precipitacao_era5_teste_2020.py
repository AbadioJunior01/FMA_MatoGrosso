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
HORAS = [f"{h:02d}:00" for h in range(0, 24)]

client = cdsapi.Client()

arquivo_prec = PASTA_SAIDA / f"era5_land_precipitacao_horaria_mt_{ANO}_{MES}.zip"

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

print(f"\nArquivo salvo: {arquivo_prec}")
print("\nDownload de precipitação horária concluído.")