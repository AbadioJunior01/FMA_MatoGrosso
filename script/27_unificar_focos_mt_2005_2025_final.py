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
# FUNÇÕES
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


def converter_numero_robusto(serie):
    return (
        serie.astype(str)
        .str.strip()
        .str.replace(",", ".", regex=False)
        .replace(["nan", "None", ""], pd.NA)
        .pipe(pd.to_numeric, errors="coerce")
    )


# ============================================================
# LEITURA E PADRONIZAÇÃO
# ============================================================

lista = []

for arq in arquivos_mt:
    print("\n" + "=" * 80)
    print(f"Lendo: {arq.name}")
    print("=" * 80)

    df = ler_csv_flexivel(arq)
    df["arquivo_origem"] = arq.name

    col_data = primeira_coluna_existente(df, ["data_pas", "DataHora", "datahora", "data_hora"])
    col_lat = primeira_coluna_existente(df, ["lat", "Latitude", "latitude"])
    col_lon = primeira_coluna_existente(df, ["lon", "Longitude", "longitude"])
    col_estado = primeira_coluna_existente(df, ["estado", "Estado"])
    col_municipio = primeira_coluna_existente(df, ["municipio", "Municipio", "Município"])
    col_bioma = primeira_coluna_existente(df, ["bioma", "Bioma"])
    col_foco_id = primeira_coluna_existente(df, ["foco_id", "FocoId", "focoid", "id", "id_bdq"])

    print("Colunas usadas:")
    print("data:", col_data)
    print("lat :", col_lat)
    print("lon :", col_lon)
    print("estado:", col_estado)
    print("municipio:", col_municipio)
    print("bioma:", col_bioma)
    print("foco_id:", col_foco_id)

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

    # Guardar colunas extras, se existirem
    for extra in ["id_bdq", "pais", "Pais", "Satelite", "DiaSemChuva", "Precipitacao", "RiscoFogo", "FRP"]:
        if extra in df.columns:
            padrao[extra] = df[extra]

    print("\nAmostra antes da conversão:")
    print(padrao[["data_pas", "lat", "lon", "estado", "municipio", "bioma"]].head(3))

    lista.append(padrao)

focos = pd.concat(lista, ignore_index=True)

print("\nBase unificada inicial:")
print(focos.shape)

# ============================================================
# CONVERSÕES ROBUSTAS
# ============================================================

# Converter data
# Converter data de forma robusta
# Arquivos antigos: 2005-09-08 18:02:00
# Arquivos novos: 2024/01/01 18:02:00

data_original = focos["data_pas"].astype(str).str.strip()

focos["data_pas"] = pd.to_datetime(
    data_original,
    errors="coerce",
    format="mixed"
)

# Segunda tentativa para versões do pandas que não aceitam format="mixed"
mask_data_invalida = focos["data_pas"].isna()

if mask_data_invalida.any():
    focos.loc[mask_data_invalida, "data_pas"] = pd.to_datetime(
        data_original[mask_data_invalida],
        errors="coerce",
        infer_datetime_format=True
    )

# Terceira tentativa específica para datas com barra: 2024/01/01 18:02:00
mask_data_invalida = focos["data_pas"].isna()

if mask_data_invalida.any():
    focos.loc[mask_data_invalida, "data_pas"] = pd.to_datetime(
        data_original[mask_data_invalida],
        errors="coerce",
        format="%Y/%m/%d %H:%M:%S"
    )

# Converter coordenadas aceitando vírgula decimal
focos["lat"] = converter_numero_robusto(focos["lat"])
focos["lon"] = converter_numero_robusto(focos["lon"])

# Diagnóstico por arquivo antes de remover
diagnostico = (
    focos.assign(
        data_valida=focos["data_pas"].notna(),
        lat_valida=focos["lat"].notna(),
        lon_valida=focos["lon"].notna()
    )
    .groupby("arquivo_origem")
    .agg(
        total=("arquivo_origem", "size"),
        datas_validas=("data_valida", "sum"),
        lat_validas=("lat_valida", "sum"),
        lon_validas=("lon_valida", "sum")
    )
    .reset_index()
)

print("\nDiagnóstico de conversão por arquivo:")
print(diagnostico.tail(5))

antes = len(focos)
focos = focos.dropna(subset=["data_pas", "lat", "lon"]).copy()
depois = len(focos)

print("\nRegistros removidos por ausência de data/coordenadas:")
print(antes - depois)

# ============================================================
# CAMPOS TEMPORAIS E FILTROS
# ============================================================

focos["ano"] = focos["data_pas"].dt.year
focos["mes"] = focos["data_pas"].dt.month
focos["dia"] = focos["data_pas"].dt.day
focos["data"] = focos["data_pas"].dt.date

focos = focos[(focos["ano"] >= 2005) & (focos["ano"] <= 2025)].copy()

focos["estado"] = focos["estado"].astype(str).str.strip().str.upper()
focos["municipio"] = focos["municipio"].astype(str).str.strip().str.upper()
focos["bioma"] = focos["bioma"].astype(str).str.strip()

antes = len(focos)
focos = focos[focos["estado"] == "MATO GROSSO"].copy()
depois = len(focos)

print("\nRegistros removidos por não serem de Mato Grosso:")
print(antes - depois)

focos["estacao"] = focos["mes"].apply(
    lambda mes: "seca" if mes in [5, 6, 7, 8, 9, 10] else "chuvosa"
)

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