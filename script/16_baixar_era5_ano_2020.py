from pathlib import Path
import cdsapi
import time

# ============================================================
# CONFIGURAÇÃO GERAL
# ============================================================

ANO = "2020"

PASTA_SAIDA = Path("dados_brutos/era5_land/ano_2020")
PASTA_MEDIA = PASTA_SAIDA / "media_diaria"
PASTA_PREC = PASTA_SAIDA / "precipitacao_horaria"

PASTA_MEDIA.mkdir(parents=True, exist_ok=True)
PASTA_PREC.mkdir(parents=True, exist_ok=True)

# Área aproximada de Mato Grosso com margem
# Formato Copernicus: [Norte, Oeste, Sul, Leste]
AREA_MT = [-7.0, -62.0, -19.0, -50.0]

MESES = [f"{m:02d}" for m in range(1, 13)]
HORAS = [f"{h:02d}:00" for h in range(0, 24)]

client = cdsapi.Client()

# ============================================================
# FUNÇÃO PARA DEFINIR DIAS DO MÊS
# ============================================================

def dias_do_mes(mes: str):
    mes_int = int(mes)

    if mes_int in [1, 3, 5, 7, 8, 10, 12]:
        return [f"{d:02d}" for d in range(1, 32)]

    if mes_int in [4, 6, 9, 11]:
        return [f"{d:02d}" for d in range(1, 31)]

    # Fevereiro de 2020 foi bissexto
    return [f"{d:02d}" for d in range(1, 30)]


# ============================================================
# LOOP DE DOWNLOAD
# ============================================================

for mes in MESES:
    dias = dias_do_mes(mes)

    print("\n" + "=" * 70)
    print(f"PROCESSANDO {ANO}-{mes}")
    print("=" * 70)

    # ------------------------------------------------------------
    # 1. MÉDIAS DIÁRIAS
    # ------------------------------------------------------------

    arquivo_media = PASTA_MEDIA / f"era5_land_media_diaria_mt_{ANO}_{mes}.zip"

    if arquivo_media.exists():
        print(f"Arquivo de médias diárias já existe. Pulando: {arquivo_media.name}")
    else:
        print(f"Baixando médias diárias para {ANO}-{mes}...")

        try:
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
                    "month": [mes],
                    "day": dias,
                    "daily_statistic": "daily_mean",
                    "time_zone": "UTC-04:00",
                    "frequency": "1_hourly",
                    "area": AREA_MT,
                    "data_format": "netcdf",
                    "download_format": "zip",
                },
                str(arquivo_media),
            )

            print(f"Médias diárias salvas em: {arquivo_media}")

        except Exception as e:
            print(f"ERRO ao baixar médias diárias de {ANO}-{mes}:")
            print(e)

    # Pequena pausa para não sobrecarregar requisições
    time.sleep(5)

    # ------------------------------------------------------------
    # 2. PRECIPITAÇÃO HORÁRIA
    # ------------------------------------------------------------

    arquivo_prec = PASTA_PREC / f"era5_land_precipitacao_horaria_mt_{ANO}_{mes}.zip"

    if arquivo_prec.exists():
        print(f"Arquivo de precipitação já existe. Pulando: {arquivo_prec.name}")
    else:
        print(f"Baixando precipitação horária para {ANO}-{mes}...")

        try:
            client.retrieve(
                "reanalysis-era5-land",
                {
                    "variable": ["total_precipitation"],
                    "year": ANO,
                    "month": [mes],
                    "day": dias,
                    "time": HORAS,
                    "area": AREA_MT,
                    "data_format": "netcdf",
                    "download_format": "zip",
                },
                str(arquivo_prec),
            )

            print(f"Precipitação horária salva em: {arquivo_prec}")

        except Exception as e:
            print(f"ERRO ao baixar precipitação de {ANO}-{mes}:")
            print(e)

    time.sleep(5)

print("\n" + "=" * 70)
print("DOWNLOAD DO ANO 2020 CONCLUÍDO")
print("=" * 70)