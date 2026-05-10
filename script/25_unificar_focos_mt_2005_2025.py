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

# Usar preferencialmente arquivos já filtrados de Mato Grosso
arquivos_mt = sorted(PASTA_FOCOS.glob("focos_br_mt_ref_*.csv"))

print("\nArquivos de Mato Grosso encontrados:")
for arq in arquivos_mt:
    print("-", arq.name)

if not arquivos_mt:
    raise FileNotFoundError(
        "Nenhum arquivo focos_br_mt_ref_*.csv encontrado em dados_brutos/focos_inpe."
    )

# ============================================================
# LEITURA DOS ARQUIVOS
# ============================================================

lista = []

for arq in arquivos_mt:
    print(f"\nLendo: {arq.name}")

    try:
        df = pd.read_csv(arq, sep=None, engine="python", encoding="utf-8")
    except UnicodeDecodeError:
        df = pd.read_csv(arq, sep=None, engine="python", encoding="latin1")

    df["arquivo_origem"] = arq.name
    lista.append(df)

focos = pd.concat(lista, ignore_index=True)

print("\nBase unificada inicial:")
print(focos.shape)

print("\nColunas encontradas:")
print(focos.columns.tolist())

# ============================================================
# PADRONIZAÇÃO
# ============================================================

# Conferir colunas essenciais
colunas_necessarias = ["foco_id", "lat", "lon", "data_pas", "estado", "municipio", "bioma"]

for col in colunas_necessarias:
    if col not in focos.columns:
        raise ValueError(f"Coluna obrigatória ausente: {col}")

# Converter data
focos["data_pas"] = pd.to_datetime(focos["data_pas"], errors="coerce")

# Remover registros sem data ou coordenadas
antes = len(focos)
focos = focos.dropna(subset=["data_pas", "lat", "lon"])
depois = len(focos)

print("\nRegistros removidos por ausência de data/coordenadas:")
print(antes - depois)

# Criar campos temporais
focos["ano"] = focos["data_pas"].dt.year
focos["mes"] = focos["data_pas"].dt.month
focos["dia"] = focos["data_pas"].dt.day
focos["data"] = focos["data_pas"].dt.date

# Filtrar período final do projeto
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
# RELATÓRIO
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