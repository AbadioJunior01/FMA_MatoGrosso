from pathlib import Path
import cdsapi
import time

# ============================================================
# CONFIGURAÇÃO GERAL
# ============================================================

ANOS = range(2005, 2026)  # 2005 até 2025

PASTA_SAIDA = Path("dados_brutos/era5_land/periodo_2005_2025")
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
# FUNÇÕES AUXILIARES
# ============================================================

def ano_bissexto(ano: int) -> bool:
    return (ano % 4 == 0 and ano % 100 != 0) or (ano % 400 == 0)


def dias_do_mes(ano: int, mes: str):
    mes_int = int(mes)

    if mes_int in [1, 3, 5, 7, 8, 10, 12]:
        return [f"{d:02d}" for d in range(1, 32)]

    if mes_int in [4, 6, 9, 11]:
        return [f"{d:02d}" for d in range(1, 31)]

    if ano_bissexto(ano):
        return [f"{d:02d}" for d in range(1, 30)]

    return [f"{d:02d}" for d in range(1, 29)]


# ============================================================
# LOOP DE DOWNLOAD
# ============================================================

for ano in ANOS:
    ano_str = str(ano)

    print("\n" + "#" * 80)
    print(f"INICIANDO DOWNLOAD DO ANO {ano_str}")
    print("#" * 80)

    for mes in MESES:
        dias = dias_do_mes(ano, mes)

        print("\n" + "=" * 70)
        print(f"PROCESSANDO {ano_str}-{mes}")
        print("=" * 70)

        # ------------------------------------------------------------
        # 1. MÉDIAS DIÁRIAS
        # ------------------------------------------------------------

        arquivo_media = PASTA_MEDIA / f"era5_land_media_diaria_mt_{ano_str}_{mes}.zip"

        if arquivo_media.exists():
            print(f"Arquivo de médias diárias já existe. Pulando: {arquivo_media.name}")
        else:
            print(f"Baixando médias diárias para {ano_str}-{mes}...")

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
                        "year": ano_str,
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
                print(f"ERRO ao baixar médias diárias de {ano_str}-{mes}:")
                print(e)

        time.sleep(5)

        # ------------------------------------------------------------
        # 2. PRECIPITAÇÃO HORÁRIA
        # ------------------------------------------------------------

        arquivo_prec = PASTA_PREC / f"era5_land_precipitacao_horaria_mt_{ano_str}_{mes}.zip"

        if arquivo_prec.exists():
            print(f"Arquivo de precipitação já existe. Pulando: {arquivo_prec.name}")
        else:
            print(f"Baixando precipitação horária para {ano_str}-{mes}...")

            try:
                client.retrieve(
                    "reanalysis-era5-land",
                    {
                        "variable": ["total_precipitation"],
                        "year": ano_str,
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
                print(f"ERRO ao baixar precipitação de {ano_str}-{mes}:")
                print(e)

        time.sleep(5)

print("\n" + "#" * 80)
print("DOWNLOAD DO PERÍODO 2005–2025 CONCLUÍDO")
print("#" * 80)