from pathlib import Path
import zipfile
import xarray as xr

# ============================================================
# CONFIGURAÇÃO
# ============================================================

PASTA_TESTE = Path("dados_brutos/era5_land/teste_2020")

arquivos_zip = list(PASTA_TESTE.glob("*.zip"))

print("\nArquivos ZIP encontrados:")
for arq in arquivos_zip:
    print("-", arq.name)

if not arquivos_zip:
    raise FileNotFoundError("Nenhum arquivo ZIP encontrado na pasta de teste.")

# ============================================================
# INSPECIONAR CADA ZIP
# ============================================================

for zip_path in arquivos_zip:
    print("\n" + "=" * 80)
    print(f"INSPECIONANDO: {zip_path.name}")
    print("=" * 80)

    pasta_extraida = PASTA_TESTE / zip_path.stem
    pasta_extraida.mkdir(parents=True, exist_ok=True)

    with zipfile.ZipFile(zip_path, "r") as zip_ref:
        zip_ref.extractall(pasta_extraida)

    arquivos_nc = list(pasta_extraida.rglob("*.nc"))

    print("\nArquivos NetCDF encontrados:")
    for nc in arquivos_nc:
        print("-", nc.name)

    if not arquivos_nc:
        print("Nenhum arquivo .nc encontrado neste ZIP.")
        continue

    for nc in arquivos_nc:
        print("\n" + "-" * 80)
        print(f"Abrindo: {nc.name}")
        print("-" * 80)

        ds = xr.open_dataset(nc)

        print("\nDimensões:")
        print(ds.dims)

        print("\nCoordenadas:")
        print(list(ds.coords))

        print("\nVariáveis:")
        print(list(ds.data_vars))

        print("\nResumo do dataset:")
        print(ds)

        ds.close()

print("\nInspeção concluída.")