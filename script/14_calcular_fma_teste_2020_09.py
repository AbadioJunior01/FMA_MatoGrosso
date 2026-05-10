from pathlib import Path
import numpy as np
import xarray as xr

# ============================================================
# CONFIGURAÇÃO
# ============================================================

ANO = "2020"
MES = "09"

ARQUIVO = Path(f"dados_processados/era5_land/teste_2020/era5_variaveis_meteorologicas_mt_{ANO}_{MES}.nc")

PASTA_SAIDA = Path("dados_processados/fma/teste_2020")
PASTA_SAIDA.mkdir(parents=True, exist_ok=True)

SAIDA = PASTA_SAIDA / f"fma_mt_{ANO}_{MES}.nc"

print("\nAbrindo dados meteorológicos processados...")
ds = xr.open_dataset(ARQUIVO)

ur = ds["umidade_relativa"]
vento = ds["vento_ms"]
prec = ds["precipitacao_mm"]

# ============================================================
# CLASSIFICAÇÃO
# ============================================================

def classificar_fma(valor):
    if valor <= 3.0:
        return 0
    elif valor <= 8.0:
        return 1
    elif valor <= 14.0:
        return 2
    elif valor <= 24.0:
        return 3
    else:
        return 4

# ============================================================
# CÁLCULO DA FMA+
# ============================================================

tempos = ds["valid_time"]

fma = xr.zeros_like(ur)
fma = fma.rename("fma_plus")

acumulado = xr.zeros_like(ur.isel(valid_time=0))

for i in range(len(tempos)):
    ur_dia = ur.isel(valid_time=i)
    vento_dia = vento.isel(valid_time=i)
    prec_dia = prec.isel(valid_time=i)

    fator_vento = np.exp(0.04 * vento_dia)
    incremento = (100 / ur_dia) * fator_vento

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

classe = xr.apply_ufunc(
    np.vectorize(classificar_fma),
    fma
)

classe = classe.rename("classe_fma")
classe.attrs["descricao"] = "0=Nulo, 1=Pequeno, 2=Médio, 3=Alto, 4=Muito alto"

ds_fma = xr.Dataset(
    {
        "fma_plus": fma,
        "classe_fma": classe,
        "umidade_relativa": ur,
        "vento_ms": vento,
        "precipitacao_mm": prec,
    }
)

ds_fma.to_netcdf(SAIDA)

print("\nArquivo FMA+ salvo em:")
print(SAIDA)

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