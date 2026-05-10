from pathlib import Path
import pandas as pd
# ============================================================
# CONFIGURAÇÃO
# ============================================================

# Troque o nome abaixo pelo nome real do seu arquivo
ARQUIVO = Path("dados_brutos/focos_inpe/focos_br_mt_ref_2003.csv")

# Pasta de saída
PASTA_SAIDA = Path("dados_processados")
PASTA_SAIDA.mkdir(parents=True, exist_ok=True)

# ============================================================
# LEITURA DO ARQUIVO
# ============================================================

print("\nLendo arquivo...")

try:
    if ARQUIVO.suffix.lower() == ".csv":
        df = pd.read_csv(ARQUIVO, sep=None, engine="python", encoding="utf-8")
    elif ARQUIVO.suffix.lower() in [".xlsx", ".xls"]:
        df = pd.read_excel(ARQUIVO)
    elif ARQUIVO.suffix.lower() == ".txt":
        df = pd.read_csv(ARQUIVO, sep=None, engine="python", encoding="utf-8")
    else:
        raise ValueError(f"Formato não reconhecido: {ARQUIVO.suffix}")

except UnicodeDecodeError:
    print("Erro com UTF-8. Tentando latin1...")
    df = pd.read_csv(ARQUIVO, sep=None, engine="python", encoding="latin1")

print("\nArquivo lido com sucesso.")

# ============================================================
# DIAGNÓSTICO
# ============================================================

print("\n============================================================")
print("DIAGNÓSTICO INICIAL DOS FOCOS DE CALOR")
print("============================================================")

print("\n1. Quantidade de linhas e colunas:")
print(df.shape)

print("\n2. Colunas encontradas:")
for col in df.columns:
    print("-", col)

print("\n3. Primeiras 5 linhas:")
print(df.head())

print("\n4. Tipos das colunas:")
print(df.dtypes)

print("\n5. Valores ausentes por coluna:")
print(df.isna().sum())

print("\n6. Resumo geral:")
print(df.describe(include="all"))

# ============================================================
# SALVAR AMOSTRA
# ============================================================

amostra = PASTA_SAIDA / "amostra_focos_1000_linhas.csv"
df.head(1000).to_csv(amostra, index=False, encoding="utf-8-sig")

relatorio = PASTA_SAIDA / "relatorio_diagnostico_focos.txt"

with open(relatorio, "w", encoding="utf-8") as f:
    f.write("DIAGNÓSTICO INICIAL DOS FOCOS DE CALOR\n")
    f.write("=" * 60 + "\n\n")

    f.write("Quantidade de linhas e colunas:\n")
    f.write(str(df.shape) + "\n\n")

    f.write("Colunas encontradas:\n")
    for col in df.columns:
        f.write(f"- {col}\n")

    f.write("\nTipos das colunas:\n")
    f.write(str(df.dtypes) + "\n\n")

    f.write("\nValores ausentes por coluna:\n")
    f.write(str(df.isna().sum()) + "\n\n")

    f.write("\nPrimeiras 5 linhas:\n")
    f.write(str(df.head()) + "\n\n")

print("\n============================================================")
print("DIAGNÓSTICO CONCLUÍDO")
print("============================================================")
print(f"Amostra salva em: {amostra}")
print(f"Relatório salvo em: {relatorio}")