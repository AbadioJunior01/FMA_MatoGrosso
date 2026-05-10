from pathlib import Path
import pandas as pd

# ============================================================
# CONFIGURAÇÃO
# ============================================================

PASTA_FOCOS = Path("dados_brutos/focos_inpe")
PASTA_SAIDA = Path("dados_processados")
PASTA_SAIDA.mkdir(parents=True, exist_ok=True)

SAIDA_PARQUET = PASTA_SAIDA / "focos_mt_2005_2023.parquet"
SAIDA_CSV = PASTA_SAIDA / "focos_mt_2005_2023.csv"

# Usar somente arquivos de Mato Grosso
arquivos = sorted(PASTA_FOCOS.glob("focos_br_mt_ref_*.csv"))

print("\nArquivos de Mato Grosso encontrados:", len(arquivos))
for arq in arquivos:
    print("-", arq.name)

if not arquivos:
    raise FileNotFoundError("Nenhum arquivo focos_br_mt_ref_*.csv foi encontrado.")

# ============================================================
# LEITURA E UNIÃO DOS ARQUIVOS
# ============================================================

lista = []

for arq in arquivos:
    print(f"\nLendo: {arq.name}")
    df = pd.read_csv(arq, sep=None, engine="python", encoding="utf-8")
    df["arquivo_origem"] = arq.name
    lista.append(df)

focos = pd.concat(lista, ignore_index=True)

print("\nBase unificada de Mato Grosso:")
print(focos.shape)

# ============================================================
# PADRONIZAÇÃO
# ============================================================

focos["data_pas"] = pd.to_datetime(focos["data_pas"], errors="coerce")

focos = focos.dropna(subset=["data_pas", "lat", "lon"])

focos["ano"] = focos["data_pas"].dt.year
focos["mes"] = focos["data_pas"].dt.month
focos["dia"] = focos["data_pas"].dt.day
focos["data"] = focos["data_pas"].dt.date

# Recorte disponível neste conjunto: 2005 a 2023
focos = focos[(focos["ano"] >= 2005) & (focos["ano"] <= 2023)]

focos["estacao"] = focos["mes"].apply(
    lambda mes: "seca" if mes in [5, 6, 7, 8, 9, 10] else "chuvosa"
)

focos["bioma"] = focos["bioma"].astype(str).str.strip()
focos["municipio"] = focos["municipio"].astype(str).str.strip()
focos["estado"] = focos["estado"].astype(str).str.strip()

# Garantia: manter apenas Mato Grosso
focos = focos[focos["estado"].str.upper() == "MATO GROSSO"]

# Remover duplicidades por foco_id, se houver
antes = len(focos)
focos = focos.drop_duplicates(subset=["foco_id"])
depois = len(focos)

print("\nDuplicidades removidas:")
print(antes - depois)

# ============================================================
# RELATÓRIO
# ============================================================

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

print("\nMunicípios com mais focos:")
print(focos["municipio"].value_counts().head(20))

# ============================================================
# SALVAR BASE
# ============================================================

try:
    focos.to_parquet(SAIDA_PARQUET, index=False)
    print("\nBase salva em Parquet:")
    print(SAIDA_PARQUET)
except Exception as e:
    print("\nNão foi possível salvar em Parquet.")
    print("Erro:", e)

focos.to_csv(SAIDA_CSV, index=False, encoding="utf-8-sig")

print("\nBase salva em CSV:")
print(SAIDA_CSV)

print("\nProcesso concluído.")