from pathlib import Path
import numpy as np
import xarray as xr
import pandas as pd

# ============================================================
# CONFIGURAÇÃO
# ============================================================

ANO = "2020"

ARQUIVO = Path(f"dados_processados/era5_land/ano_2020/era5_variaveis_meteorologicas_mt_{ANO}.nc")

PASTA_SAIDA = Path("dados_processados/fma/ano_2020")
PASTA_SAIDA.mkdir(parents=True, exist_ok=True)

SAIDA_NC = PASTA_SAIDA / f"fma_mt_{ANO}.nc"
SAIDA_RESUMO = PASTA_SAIDA / f"resumo_fma_mt_{ANO}.csv"
SAIDA_CLASSES = PASTA_SAIDA / f"classes_fma_mt_{ANO}.csv"

print("\nAbrindo dados meteorológicos processados...")
ds = xr.open_dataset(ARQUIVO)

ur = ds["umidade_relativa"]
vento = ds["vento_ms"]
prec = ds["precipitacao_mm"]

# ============================================================
# FUNÇÃO DE CLASSIFICAÇÃO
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

# acumulador espacial: matriz latitude x longitude
acumulado = xr.zeros_like(ur.isel(valid_time=0))

print("\nCalculando FMA+ diária para o ano inteiro...")

for i in range(len(tempos)):
    ur_dia = ur.isel(valid_time=i)
    vento_dia = vento.isel(valid_time=i)
    prec_dia = prec.isel(valid_time=i)

    fator_vento = np.exp(0.04 * vento_dia)
    incremento = (100 / ur_dia) * fator_vento

    acumulado_corrigido = acumulado.copy()

    # Regra de correção por precipitação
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
# CLASSIFICAÇÃO
# ============================================================

print("\nClassificando graus de perigo...")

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
ds_fma["precipitacao_mm"].attrs["descricao"] = "Precipitação diária obtida pelo máximo diário da variável acumulada tp"

ds_fma.to_netcdf(SAIDA_NC)

print("\nArquivo anual da FMA+ salvo em:")
print(SAIDA_NC)

# ============================================================
# RESUMO GERAL
# ============================================================

print("\nResumo geral da FMA+ em 2020:")
print("Mínimo:", float(ds_fma["fma_plus"].min()))
print("Médio :", float(ds_fma["fma_plus"].mean()))
print("Máximo:", float(ds_fma["fma_plus"].max()))

# ============================================================
# DISTRIBUIÇÃO GERAL DAS CLASSES
# ============================================================

classes, contagens = np.unique(ds_fma["classe_fma"].values, return_counts=True)

nomes = {
    0: "Nulo",
    1: "Pequeno",
    2: "Médio",
    3: "Alto",
    4: "Muito alto"
}

total = contagens.sum()

tabela_classes = pd.DataFrame({
    "classe": classes.astype(int),
    "grau_perigo": [nomes[int(c)] for c in classes],
    "n_celulas_dias": contagens,
    "percentual": contagens / total * 100
})

print("\nDistribuição geral das classes:")
print(tabela_classes)

tabela_classes.to_csv(SAIDA_CLASSES, index=False, encoding="utf-8-sig")


print("\nArquivos salvos:")
print(SAIDA_NC)
print(SAIDA_CLASSES)
print(SAIDA_RESUMO)

ds.close()
ds_fma.close()

print("\nProcesso concluído.")