from pathlib import Path
import pandas as pd

# ============================================================
# CONFIGURAÇÃO
# ============================================================

ARQUIVO = Path("dados_processados/focos_mt_2005_2023.parquet")

PASTA_TABELAS = Path("resultados/tabelas")
PASTA_TABELAS.mkdir(parents=True, exist_ok=True)

print("\nLendo base processada de focos...")
focos = pd.read_parquet(ARQUIVO)

print("\nBase carregada com sucesso.")
print("Linhas:", len(focos))
print("Colunas:", focos.columns.tolist())

# ============================================================
# TABELAS-RESUMO
# ============================================================

focos_ano = (
    focos.groupby("ano")
    .size()
    .reset_index(name="n_focos")
    .sort_values("ano")
)

focos_mes = (
    focos.groupby("mes")
    .size()
    .reset_index(name="n_focos")
    .sort_values("mes")
)

focos_estacao = (
    focos.groupby("estacao")
    .size()
    .reset_index(name="n_focos")
    .sort_values("n_focos", ascending=False)
)

focos_bioma = (
    focos.groupby("bioma")
    .size()
    .reset_index(name="n_focos")
    .sort_values("n_focos", ascending=False)
)

focos_ano_bioma = (
    focos.groupby(["ano", "bioma"])
    .size()
    .reset_index(name="n_focos")
    .sort_values(["ano", "bioma"])
)

focos_estacao_bioma = (
    focos.groupby(["estacao", "bioma"])
    .size()
    .reset_index(name="n_focos")
    .sort_values(["estacao", "bioma"])
)

focos_municipio = (
    focos.groupby("municipio")
    .size()
    .reset_index(name="n_focos")
    .sort_values("n_focos", ascending=False)
)

# ============================================================
# SALVAR TABELAS
# ============================================================

focos_ano.to_csv(PASTA_TABELAS / "focos_por_ano.csv", index=False, encoding="utf-8-sig")
focos_mes.to_csv(PASTA_TABELAS / "focos_por_mes.csv", index=False, encoding="utf-8-sig")
focos_estacao.to_csv(PASTA_TABELAS / "focos_por_estacao.csv", index=False, encoding="utf-8-sig")
focos_bioma.to_csv(PASTA_TABELAS / "focos_por_bioma.csv", index=False, encoding="utf-8-sig")
focos_ano_bioma.to_csv(PASTA_TABELAS / "focos_por_ano_bioma.csv", index=False, encoding="utf-8-sig")
focos_estacao_bioma.to_csv(PASTA_TABELAS / "focos_por_estacao_bioma.csv", index=False, encoding="utf-8-sig")
focos_municipio.to_csv(PASTA_TABELAS / "focos_por_municipio.csv", index=False, encoding="utf-8-sig")

# ============================================================
# MOSTRAR RESULTADOS
# ============================================================

print("\n============================================================")
print("FOCOS POR ANO")
print("============================================================")
print(focos_ano)

print("\n============================================================")
print("FOCOS POR MÊS")
print("============================================================")
print(focos_mes)

print("\n============================================================")
print("FOCOS POR ESTAÇÃO")
print("============================================================")
print(focos_estacao)

print("\n============================================================")
print("FOCOS POR BIOMA")
print("============================================================")
print(focos_bioma)

print("\n============================================================")
print("20 MUNICÍPIOS COM MAIS FOCOS")
print("============================================================")
print(focos_municipio.head(20))

print("\nTabelas salvas em:")
print(PASTA_TABELAS)

print("\nProcesso concluído.")