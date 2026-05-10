from pathlib import Path
import pandas as pd

# ============================================================
# CONFIGURAÇÃO
# ============================================================

PASTA_FOCOS = Path("dados_brutos/focos_inpe")
PASTA_SAIDA = Path("dados_processados")
PASTA_SAIDA.mkdir(parents=True, exist_ok=True)

SAIDA_PARQUET = PASTA_SAIDA / "focos_mt_2005_2025.parquet"
SAIDA_CSV = PASTA_SAIDA / "focos_mt_2005_2025.csv"

arquivos_mt = sorted(PASTA_FOCOS.glob("focos_br_mt_ref_*.csv"))

print("\nArquivos de Mato Grosso encontrados:")
for arq in arquivos_mt:
    print("-", arq.name)

if not arquivos_mt:
    raise FileNotFoundError("Nenhum arquivo focos_br_mt_ref_*.csv encontrado.")

# ============================================================
# FUNÇÃO DE LEITURA
# ============================================================

def ler_csv_flexivel(caminho):
    try:
        return pd.read_csv(caminho, sep=None, engine="python", encoding="utf-8")
    except UnicodeDecodeError:
        return pd.read_csv(caminho, sep=None, engine="python", encoding="latin1")


def primeira_coluna_existente(df, colunas):
    for col in colunas:
        if col in df.columns:
            return col
    return None


# ============================================================
# LEITURA E PADRONIZAÇÃO INDIVIDUAL
# ============================================================

lista = []

for arq in arquivos_mt:
    print(f"\nLendo: {arq.name}")

    df = ler_csv_flexivel(arq)
    df["arquivo_origem"] = arq.name

    # Identificar colunas possíveis
    col_data = primeira_coluna_existente(df, ["data_pas", "DataHora", "datahora", "data_hora"])
    col_lat = primeira_coluna_existente(df, ["lat", "Latitude", "latitude"])
    col_lon = primeira_coluna_existente(df, ["lon", "Longitude", "longitude"])
    col_estado = primeira_coluna_existente(df, ["estado", "Estado"])
    col_municipio = primeira_coluna_existente(df, ["municipio", "Municipio", "Município"])
    col_bioma = primeira_coluna_existente(df, ["bioma", "Bioma"])
    col_foco_id = primeira_coluna_existente(df, ["foco_id", "FocoId", "focoid", "id"])

    print("Colunas usadas:")
    print("data:", col_data)
    print("lat :", col_lat)
    print("lon :", col_lon)
    print("estado:", col_estado)
    print("municipio:", col_municipio)
    print("bioma:", col_bioma)
    print("foco_id:", col_foco_id)

    # Criar dataframe padronizado
    padrao = pd.DataFrame()

    if col_foco_id:
        padrao["foco_id"] = df[col_foco_id].astype(str)
    else:
        padrao["foco_id"] = arq.stem + "_" + df.index.astype(str)

    padrao["data_pas"] = df[col_data] if col_data else pd.NA
    padrao["lat"] = df[col_lat] if col_lat else pd.NA
    padrao["lon"] = df[col_lon] if col_lon else pd.NA
    padrao["estado"] = df[col_estado] if col_estado else "MATO GROSSO"
    padrao["municipio"] = df[col_municipio] if col_municipio else pd.NA
    padrao["bioma"] = df[col_bioma] if col_bioma else pd.NA
    padrao["arquivo_origem"] = arq.name

    # Manter algumas colunas extras se existirem
    for extra in ["id_bdq", "pais", "Pais", "Satelite", "DiaSemChuva", "Precipitacao", "RiscoFogo", "FRP"]:
        if extra in df.columns:
            padrao[extra] = df[extra]

    lista.append(padrao)

focos = pd.concat(lista, ignore_index=True)

print("\nBase unificada inicial padronizada:")
print(focos.shape)

print("\nColunas padronizadas:")
print(focos.columns.tolist())

# ============================================================
# TRATAMENTO
# ============================================================

# Converter data
focos["data_pas"] = pd.to_datetime(focos["data_pas"], errors="coerce")

# Converter coordenadas
focos["lat"] = pd.to_numeric(focos["lat"], errors="coerce")
focos["lon"] = pd.to_numeric(focos["lon"], errors="coerce")

antes = len(focos)
focos = focos.dropna(subset=["data_pas", "lat", "lon"])
depois = len(focos)

print("\nRegistros removidos por ausência de data/coordenadas:")
print(antes - depois)

# Campos temporais
focos["ano"] = focos["data_pas"].dt.year
focos["mes"] = focos["data_pas"].dt.month
focos["dia"] = focos["data_pas"].dt.day
focos["data"] = focos["data_pas"].dt.date

# Filtrar período final
focos = focos[(focos["ano"] >= 2005) & (focos["ano"] <= 2025)].copy()

# Padronizar textos
focos["estado"] = focos["estado"].astype(str).str.strip().str.upper()
focos["municipio"] = focos["municipio"].astype(str).str.strip().str.upper()
focos["bioma"] = focos["bioma"].astype(str).str.strip()

# Garantir Mato Grosso
antes = len(focos)
focos = focos[focos["estado"] == "MATO GROSSO"].copy()
depois = len(focos)

print("\nRegistros removidos por não serem de Mato Grosso:")
print(antes - depois)

# Estação climática simplificada
focos["estacao"] = focos["mes"].apply(
    lambda mes: "seca" if mes in [5, 6, 7, 8, 9, 10] else "chuvosa"
)

# Remover duplicidades
antes = len(focos)
focos = focos.drop_duplicates(subset=["foco_id"])
depois = len(focos)

print("\nDuplicidades removidas por foco_id:")
print(antes - depois)

# ============================================================
# RELATÓRIO FINAL
# ============================================================

print("\n============================================================")
print("BASE FINAL DE FOCOS — MATO GROSSO 2005–2025")
print("============================================================")

print("\nQuantidade final de registros:")
print(len(focos))

print("\nPeríodo final:")
print(focos["ano"].min(), "-", focos["ano"].max())

print("\nFocos por ano:")
print(focos["ano"].value_counts().sort_index())

print("\nFocos por bioma:")
print(focos["bioma"].value_counts())

print("\nFocos por estação:")
print(focos["estacao"].value_counts())

print("\n20 municípios com mais focos:")
print(focos["municipio"].value_counts().head(20))

# ============================================================
# SALVAR
# ============================================================

focos.to_parquet(SAIDA_PARQUET, index=False)
focos.to_csv(SAIDA_CSV, index=False, encoding="utf-8-sig")

print("\nArquivos salvos:")
print(SAIDA_PARQUET)
print(SAIDA_CSV)

print("\nProcesso concluído.")