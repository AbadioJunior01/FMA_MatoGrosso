from pathlib import Path
import numpy as np
import xarray as xr

# ============================================================
# CONFIGURAÇÃO
# ============================================================

ARQUIVO = Path("dados_processados/era5_land/teste_2020/era5_variaveis_meteorologicas_mt_2020_01.nc")

PASTA_SAIDA = Path("dados_processados/fma/teste_2020")
PASTA_SAIDA.mkdir(parents=True, exist_ok=True)

SAIDA = PASTA_SAIDA / "fma_mt_2020_01.nc"

print("\nAbrindo dados meteorológicos processados...")
ds = xr.open_dataset(ARQUIVO)

ur = ds["umidade_relativa"]
vento = ds["vento_ms"]
prec = ds["precipitacao_mm"]

# ============================================================
# FUNÇÃO DE CLASSIFICAÇÃO DA FMA+
# ============================================================

def classificar_fma(valor):
    if valor <= 3.0:
        return 0  # Nulo
    elif valor <= 8.0:
        return 1  # Pequeno
    elif valor <= 14.0:
        return 2  # Médio
    elif valor <= 24.0:
        return 3  # Alto
    else:
        return 4  # Muito alto

# ============================================================
# CÁLCULO DA FMA+
# ============================================================

tempos = ds["valid_time"]
latitudes = ds["latitude"]
longitudes = ds["longitude"]

fma = xr.zeros_like(ur)
fma = fma.rename("fma_plus")

# acumulador espacial: uma matriz latitude x longitude
acumulado = xr.zeros_like(ur.isel(valid_time=0))

for i in range(len(tempos)):
    ur_dia = ur.isel(valid_time=i)
    vento_dia = vento.isel(valid_time=i)
    prec_dia = prec.isel(valid_time=i)

    # fator de propagação do vento
    fator_vento = np.exp(0.04 * vento_dia)

    # incremento diário da FMA+
    incremento = (100 / ur_dia) * fator_vento

    # regra provisória de precipitação
    # <= 2,4 mm: mantém acumulado
    # 2,5 a 4,9 mm: reduz 30%
    # 5,0 a 9,9 mm: reduz 60%
    # 10,0 a 12,9 mm: reduz 80%
    # > 12,9 mm: zera acumulado

    acumulado_corrigido = acumulado.copy()

    acumulado_corrigido = xr.where(
        (prec_dia >= 2.5) & (prec_dia < 5.0),
        acumulado * 0.7,
        acumulado_corrigido
    )

    acumulado_corrigido = xr.where(
        (prec_dia >= 5.0) & (prec_dia < 10.0),
        acumulado * 0.4,
        acumulado_corrigido
    )

    acumulado_corrigido = xr.where(
        (prec_dia >= 10.0) & (prec_dia <= 12.9),
        acumulado * 0.2,
        acumulado_corrigido
    )

    acumulado_corrigido = xr.where(
        prec_dia > 12.9,
        0,
        acumulado_corrigido
    )

    acumulado = acumulado_corrigido + incremento

    fma[i, :, :] = acumulado

# ============================================================
# CLASSIFICAÇÃO DAS CLASSES DE PERIGO
# ============================================================

classe = xr.apply_ufunc(
    np.vectorize(classificar_fma),
    fma
)

classe = classe.rename("classe_fma")

classe.attrs["descricao"] = "0=Nulo, 1=Pequeno, 2=Médio, 3=Alto, 4=Muito alto"

# ============================================================
# DATASET FINAL
# ============================================================

ds_fma = xr.Dataset(
    {
        "fma_plus": fma,
        "classe_fma": classe,
        "umidade_relativa": ur,
        "vento_ms": vento,
        "precipitacao_mm": prec,
    }
)

ds_fma["fma_plus"].attrs["descricao"] = "Fórmula de Monte Alegre Alterada"
ds_fma["classe_fma"].attrs["descricao"] = "Classes de perigo da FMA+"

ds_fma.to_netcdf(SAIDA)

print("\nArquivo FMA+ salvo em:")
print(SAIDA)

# ============================================================
# RESUMO
# ============================================================

print("\nResumo da FMA+ calculada:")
print("Mínimo:", float(ds_fma["fma_plus"].min()))
print("Médio :", float(ds_fma["fma_plus"].mean()))
print("Máximo:", float(ds_fma["fma_plus"].max()))

print("\nDistribuição das classes:")

classes, contagens = np.unique(ds_fma["classe_fma"].values, return_counts=True)

nomes = {
    0: "Nulo",
    1: "Pequeno",
    2: "Médio",
    3: "Alto",
    4: "Muito alto"
}

for c, n in zip(classes, contagens):
    print(f"{int(c)} - {nomes[int(c)]}: {n}")

print("\nProcesso concluído.")