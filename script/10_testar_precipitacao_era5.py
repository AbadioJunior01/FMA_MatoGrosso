from pathlib import Path
import xarray as xr

# Arquivo de precipitação horária extraído
ARQUIVO_TP = Path(
    "dados_brutos/era5_land/teste_2020/"
    "era5_land_precipitacao_horaria_mt_2020_01/data_0.nc"
)

print("\nAbrindo arquivo de precipitação...")
ds = xr.open_dataset(ARQUIVO_TP)

tp = ds["tp"]

print("\nResumo original da variável tp:")
print(tp)

print("\nValores gerais de tp em metros:")
print("Mínimo:", float(tp.min()))
print("Médio :", float(tp.mean()))
print("Máximo:", float(tp.max()))

print("\nValores gerais de tp em mm:")
tp_mm = tp * 1000
print("Mínimo:", float(tp_mm.min()))
print("Médio :", float(tp_mm.mean()))
print("Máximo:", float(tp_mm.max()))

# Diferentes formas de agregação diária
prec_soma = tp.resample(valid_time="1D").sum() * 1000
prec_media = tp.resample(valid_time="1D").mean() * 1000
prec_max = tp.resample(valid_time="1D").max() * 1000
prec_ultimo = tp.resample(valid_time="1D").last() * 1000

print("\nComparação das agregações diárias em mm:")
print("\nSOMA diária:")
print("Mínimo:", float(prec_soma.min()))
print("Médio :", float(prec_soma.mean()))
print("Máximo:", float(prec_soma.max()))

print("\nMÉDIA diária:")
print("Mínimo:", float(prec_media.min()))
print("Médio :", float(prec_media.mean()))
print("Máximo:", float(prec_media.max()))

print("\nMÁXIMO diário:")
print("Mínimo:", float(prec_max.min()))
print("Médio :", float(prec_max.mean()))
print("Máximo:", float(prec_max.max()))

print("\nÚLTIMO valor diário:")
print("Mínimo:", float(prec_ultimo.min()))
print("Médio :", float(prec_ultimo.mean()))
print("Máximo:", float(prec_ultimo.max()))

# Mostrar série temporal de um ponto da grade
ponto = tp_mm.isel(latitude=60, longitude=60)

print("\nSérie horária de um ponto central da grade:")
print(ponto.to_dataframe().head(48))

ds.close()

print("\nTeste concluído.")
