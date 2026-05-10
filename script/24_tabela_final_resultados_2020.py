from pathlib import Path
import pandas as pd
import numpy as np

# ============================================================
# CONFIGURAÇÃO
# ============================================================

PASTA_INTEGRADO = Path("dados_processados/integrado")
PASTA_ESTAT = Path("resultados/estatisticas/fma_focos_2020")
PASTA_SAIDA = Path("resultados/tabelas_finais")
PASTA_SAIDA.mkdir(parents=True, exist_ok=True)

ARQ_FOCOS_CLASSE = PASTA_INTEGRADO / "resumo_focos_por_classe_fma_2020.csv"
ARQ_TAXA_CLASSE = PASTA_ESTAT / "taxa_focos_por_classe_fma_2020.csv"
ARQ_SPEARMAN_GERAL = PASTA_ESTAT / "spearman_geral_2020.csv"
ARQ_SPEARMAN_MENSAL = PASTA_ESTAT / "spearman_mensal_2020.csv"
ARQ_IRR_NB = PASTA_ESTAT / "razao_taxas_binomial_negativa_2020.csv"

SAIDA_EXCEL = PASTA_SAIDA / "tabela_final_resultados_fma_focos_2020.xlsx"
SAIDA_CSV = PASTA_SAIDA / "tabela_final_classes_fma_focos_2020.csv"
SAIDA_TXT = PASTA_SAIDA / "interpretacao_resultados_2020.txt"

# ============================================================
# LEITURA DOS ARQUIVOS
# ============================================================

print("\nLendo arquivos...")

focos_classe = pd.read_csv(ARQ_FOCOS_CLASSE)
taxa_classe = pd.read_csv(ARQ_TAXA_CLASSE)
spearman_geral = pd.read_csv(ARQ_SPEARMAN_GERAL)
spearman_mensal = pd.read_csv(ARQ_SPEARMAN_MENSAL)
irr_nb = pd.read_csv(ARQ_IRR_NB)

# ============================================================
# PADRONIZAÇÃO
# ============================================================

ordem_classes = {
    0: "Nulo",
    1: "Pequeno",
    2: "Médio",
    3: "Alto",
    4: "Muito alto"
}

# ============================================================
# TABELA PRINCIPAL POR CLASSE
# ============================================================

tabela = taxa_classe.merge(
    focos_classe[["classe_fma", "percentual"]],
    on="classe_fma",
    how="left",
    suffixes=("", "_focos")
)

tabela = tabela.rename(columns={
    "classe_fma": "Classe FMA+",
    "grau_perigo_fma": "Grau de perigo",
    "n_celulas_dias": "Células/dias avaliadas",
    "n_focos": "Nº de focos",
    "percentual": "Percentual de focos (%)",
    "taxa_focos_por_100mil_celulas_dias": "Taxa por 100 mil células/dias"
})

# ============================================================
# EXTRAIR RAZÕES DE TAXAS DA BINOMIAL NEGATIVA
# ============================================================

# Classe Nulo é referência
rr_linhas = []

rr_linhas.append({
    "Classe FMA+": 0,
    "Razão de taxas": 1.0,
    "IC 2,5%": 1.0,
    "IC 97,5%": 1.0,
    "p-valor modelo": np.nan,
    "Interpretação do modelo": "Referência"
})

for classe in [1, 2, 3, 4]:
    var_modelo = f"C(classe_fma)[T.{classe}]"

    linha = irr_nb[irr_nb["variavel"] == var_modelo]

    if len(linha) == 0:
        rr_linhas.append({
            "Classe FMA+": classe,
            "Razão de taxas": np.nan,
            "IC 2,5%": np.nan,
            "IC 97,5%": np.nan,
            "p-valor modelo": np.nan,
            "Interpretação do modelo": "Não encontrado"
        })
    else:
        linha = linha.iloc[0]

        rr_linhas.append({
            "Classe FMA+": classe,
            "Razão de taxas": linha["razao_taxas"],
            "IC 2,5%": linha["ic_2_5"],
            "IC 97,5%": linha["ic_97_5"],
            "p-valor modelo": linha["P>|z|"],
            "Interpretação do modelo": f"{linha['razao_taxas']:.2f} vezes a taxa da classe Nulo"
        })

rr_df = pd.DataFrame(rr_linhas)

tabela_final = tabela.merge(
    rr_df,
    on="Classe FMA+",
    how="left"
)

# Reordenar
tabela_final["Grau de perigo"] = tabela_final["Classe FMA+"].map(ordem_classes)

tabela_final = tabela_final[
    [
        "Classe FMA+",
        "Grau de perigo",
        "Células/dias avaliadas",
        "Nº de focos",
        "Percentual de focos (%)",
        "Taxa por 100 mil células/dias",
        "Razão de taxas",
        "IC 2,5%",
        "IC 97,5%",
        "p-valor modelo",
        "Interpretação do modelo"
    ]
]

# Arredondamento
colunas_arredondar = [
    "Percentual de focos (%)",
    "Taxa por 100 mil células/dias",
    "Razão de taxas",
    "IC 2,5%",
    "IC 97,5%",
    "p-valor modelo"
]

for col in colunas_arredondar:
    tabela_final[col] = tabela_final[col].astype(float).round(4)

# ============================================================
# TABELA RESUMO GERAL
# ============================================================

rho = float(spearman_geral.loc[0, "rho_spearman"])
p_spearman = float(spearman_geral.loc[0, "p_valor"])
n_obs = int(spearman_geral.loc[0, "n_observacoes"])

total_focos = tabela_final["Nº de focos"].sum()

focos_alto_muito = tabela_final[
    tabela_final["Grau de perigo"].isin(["Alto", "Muito alto"])
]["Nº de focos"].sum()

perc_alto_muito = focos_alto_muito / total_focos * 100

focos_muito_alto = tabela_final[
    tabela_final["Grau de perigo"] == "Muito alto"
]["Nº de focos"].sum()

perc_muito_alto = focos_muito_alto / total_focos * 100

resumo_geral = pd.DataFrame({
    "Indicador": [
        "Total de focos analisados em 2020",
        "Focos em classe Muito alto",
        "Percentual de focos em Muito alto",
        "Focos em classes Alto + Muito alto",
        "Percentual de focos em Alto + Muito alto",
        "Correlação de Spearman geral",
        "p-valor da correlação de Spearman",
        "Número de observações célula/dia",
        "Modelo recomendado"
    ],
    "Valor": [
        total_focos,
        focos_muito_alto,
        round(perc_muito_alto, 2),
        focos_alto_muito,
        round(perc_alto_muito, 2),
        round(rho, 4),
        p_spearman,
        n_obs,
        "Regressão binomial negativa"
    ]
})

# ============================================================
# INTERPRETAÇÃO TEXTUAL
# ============================================================

linha_muito_alto = tabela_final[tabela_final["Grau de perigo"] == "Muito alto"].iloc[0]

texto = f"""
RESULTADOS ESTATÍSTICOS — FMA+ E FOCOS DE CALOR EM MATO GROSSO, 2020

Foram analisados {total_focos:,} focos de calor registrados em Mato Grosso no ano de 2020.

A maior parte dos focos ocorreu em áreas e dias classificados como de perigo muito alto pela FMA+.
A classe Muito alto concentrou {int(focos_muito_alto):,} focos, correspondendo a {perc_muito_alto:.2f}% do total.
Quando consideradas conjuntamente as classes Alto e Muito alto, foram registrados {int(focos_alto_muito):,} focos, equivalentes a {perc_alto_muito:.2f}% do total.

A taxa de focos na classe Muito alto foi de {linha_muito_alto["Taxa por 100 mil células/dias"]:.2f} focos por 100 mil células/dias.
Na regressão binomial negativa, a classe Muito alto apresentou razão de taxas de {linha_muito_alto["Razão de taxas"]:.2f}, com intervalo de confiança de {linha_muito_alto["IC 2,5%"]:.2f} a {linha_muito_alto["IC 97,5%"]:.2f}.
Isso indica que, controlando o efeito mensal, áreas e dias classificados como Muito alto apresentaram taxa esperada de focos aproximadamente {linha_muito_alto["Razão de taxas"]:.2f} vezes maior que áreas e dias classificados como Nulo.

A correlação de Spearman geral entre FMA+ e número de focos por célula/dia foi positiva, porém fraca, com rho = {rho:.4f}.
Esse resultado deve ser interpretado considerando a grande quantidade de células/dias sem ocorrência de focos de calor.

A regressão binomial negativa mostrou-se mais adequada que a regressão de Poisson, pois corrigiu o problema de superdispersão identificado no modelo inicial.
"""

# ============================================================
# SALVAR RESULTADOS
# ============================================================

tabela_final.to_csv(SAIDA_CSV, index=False, encoding="utf-8-sig")

with open(SAIDA_TXT, "w", encoding="utf-8") as f:
    f.write(texto)

# Excel com várias abas
with pd.ExcelWriter(SAIDA_EXCEL, engine="openpyxl") as writer:
    tabela_final.to_excel(writer, sheet_name="Tabela final classes", index=False)
    resumo_geral.to_excel(writer, sheet_name="Resumo geral", index=False)
    spearman_geral.to_excel(writer, sheet_name="Spearman geral", index=False)
    spearman_mensal.to_excel(writer, sheet_name="Spearman mensal", index=False)
    irr_nb.to_excel(writer, sheet_name="Binomial negativa", index=False)

print("\nTabela final por classe:")
print(tabela_final)

print("\nResumo geral:")
print(resumo_geral)

print("\nArquivos gerados:")
print(SAIDA_EXCEL)
print(SAIDA_CSV)
print(SAIDA_TXT)

print("\nProcesso concluído.")