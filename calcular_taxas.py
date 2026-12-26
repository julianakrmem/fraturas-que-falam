"""Calcula as taxas por 100 mil crianças de 0 a 9 anos, por estado e região.

Junta as internações por agressões (SIH/SUS) com a população residente de
0 a 9 anos (projeção do IBGE, edição 2018, via TabNet) e salva
dados/taxas_por_uf.csv. A taxa usa pessoa-ano: soma das populações dos
onze anos no denominador, o que equivale à taxa média anual do período.

Uso:  python3 calcular_taxas.py
"""

import csv
from pathlib import Path

DADOS = Path(__file__).parent / "dados"
ANOS = list(range(2015, 2026))


def ler(nome: str) -> list[list[str]]:
    with (DADOS / nome).open(encoding="utf-8") as arquivo:
        return list(csv.reader(arquivo))


def inteiro(texto: str) -> int:
    return 0 if texto.strip() in ("-", "") else int(texto)


def internacoes_por_local(nome: str) -> dict[str, int]:
    linhas = ler(nome)
    colunas = [i for i, ano in enumerate(linhas[0])
               if ano.isdigit() and int(ano) in ANOS]
    return {linha[0]: sum(inteiro(linha[i]) for i in colunas)
            for linha in linhas[1:-1]}


def pessoa_ano(nome: str) -> dict[str, int]:
    linhas = ler(nome)
    return {linha[0]: sum(int(valor) for valor in linha[1:])
            for linha in linhas[1:-1]}


def main() -> None:
    casos_uf = internacoes_por_local("por_uf_por_ano.csv")
    pop_uf = pessoa_ano("populacao_por_uf_ano.csv")
    obitos = {linha[0]: inteiro(linha[1]) for linha in ler("obitos_por_uf.csv")[1:-1]}

    linhas = [["Unidade da Federação", "Internações 2015-2025", "Óbitos",
               "População média de 0 a 9 anos", "Taxa por 100 mil crianças/ano"]]
    for uf, casos in sorted(casos_uf.items(), key=lambda item: -item[1] / pop_uf[item[0]]):
        taxa = casos / pop_uf[uf] * 100_000
        linhas.append([uf, casos, obitos.get(uf, 0),
                       round(pop_uf[uf] / len(ANOS)), f"{taxa:.2f}".replace(".", ",")])

    total_casos = sum(casos_uf.values())
    total_pop = sum(pop_uf.values())
    linhas.append(["Brasil", total_casos, sum(obitos.values()),
                   round(total_pop / len(ANOS)),
                   f"{total_casos / total_pop * 100_000:.2f}".replace(".", ",")])

    with (DADOS / "taxas_por_uf.csv").open("w", newline="", encoding="utf-8") as arquivo:
        csv.writer(arquivo).writerows(linhas)
    for linha in linhas:
        print(linha)


if __name__ == "__main__":
    main()
