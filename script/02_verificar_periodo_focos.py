from pathlib import Path
import pandas as pd

PASTA_FOCOS = Path("dados_brutos/focos_inpe")
SAIDA = Path("dados_processados/focos_mt_2005_2025.parquet")

arquivos = sorted(PASTA_FOCOS.glob("*.csv"))

print(f"Arquivos encontrados: {len(arquivos)}")
for arq in arquivos:
    print("-", arq.name)

lista = []

for arq in arquivos:
    print(f"\nLendo: {arq.name}")
    df = pd.read_csv(arq, sep=None, engine="python", encoding="utf-8")
    df["arquivo_origem"] = arq.name
    lista.append(df)

focos = pd.concat(lista, ignore_index=True)

print("\nBase unificada:")
print(focos.shape)

focos["data_pas"] = pd.to_datetime(focos["data_pas"], errors="coerce")

focos = focos.dropna(subset=["data_pas", "lat", "lon"])

focos["ano"] = focos["data_pas"].dt.year
focos["mes"] = focos["data_pas"].dt.month
focos["dia"] = focos["data_pas"].dt.day
focos["data"] = focos["data_pas"].dt.date

focos = focos[(focos["ano"] >= 2005) & (focos["ano"] <= 2025)]

focos["estacao"] = focos["mes"].apply(
    lambda mes: "seca" if mes in [5, 6, 7, 8, 9, 10] else "chuvosa"
)

focos["bioma"] = focos["bioma"].astype(str).str.strip()
focos["municipio"] = focos["municipio"].astype(str).str.strip()

SAIDA.parent.mkdir(parents=True, exist_ok=True)
focos.to_parquet(SAIDA, index=False)

print("\nBase final salva em:")
print(SAIDA)

print("\nQuantidade final de registros:")
print(len(focos))

print("\nPeríodo final:")
print(focos["ano"].min(), "-", focos["ano"].max())

print("\nFocos por ano:")
print(focos["ano"].value_counts().sort_index())

print("\nFocos por bioma:")
print(focos["bioma"].value_counts())