"""Gera os gráficos do painel Fraturas que Falam a partir dos CSVs de dados/.

Uso:  python3 gerar_graficos.py
"""

import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter

PASTA = Path(__file__).parent
DADOS = PASTA / "dados"
GRAFICOS = PASTA / "graficos"

# Paleta do painel: azul-petróleo, coral, âmbar e verde-água
AZUL = "#1f5c78"
CORAL = "#e4572e"
AMBAR = "#f2a541"
VERDE = "#2a9d8f"
CINZA = "#8a94a6"
TINTA = "#1c2430"

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "text.color": TINTA,
    "axes.edgecolor": "#d7dde5",
    "axes.labelcolor": TINTA,
    "xtick.color": "#55606e",
    "ytick.color": "#55606e",
    "axes.grid": True,
    "grid.color": "#e6ebf0",
    "figure.facecolor": "white",
    "axes.facecolor": "white",
    "savefig.dpi": 200,
})

milhar = FuncFormatter(lambda v, _: f"{v:,.0f}".replace(",", "."))


def ler(nome: str) -> list[list[str]]:
    with (DADOS / nome).open(encoding="utf-8") as arquivo:
        return list(csv.reader(arquivo))


def numero(texto: str) -> float:
    return float(texto.replace(".", "").replace(",", "."))


def serie(nome: str) -> tuple[list[int], list[float]]:
    linhas = ler(nome)
    pares = [(int(l[0]), numero(l[1])) for l in linhas[1:] if l[0].isdigit()]
    return [a for a, _ in pares], [v for _, v in pares]


def salvar(figura, nome: str) -> None:
    GRAFICOS.mkdir(exist_ok=True)
    figura.tight_layout()
    figura.savefig(GRAFICOS / nome, bbox_inches="tight")
    plt.close(figura)
    print(nome)


def grafico_serie() -> None:
    anos, internacoes = serie("agressoes_por_ano.csv")
    _, obitos = serie("obitos_por_ano.csv")
    figura, eixo = plt.subplots(figsize=(9, 4.2))
    eixo.axvspan(2019.6, 2022.4, color=AMBAR, alpha=0.13, zorder=0)
    eixo.text(2021, max(internacoes) * 0.97, "pandemia", ha="center", va="top",
              fontsize=9, color="#8a5a12")
    eixo.plot(anos, internacoes, color=CORAL, linewidth=2.6, marker="o", markersize=5,
              label="Internações por agressões")
    eixo.fill_between(anos, internacoes, color=CORAL, alpha=0.10)
    for ano, valor in zip(anos, internacoes):
        eixo.annotate(f"{valor:.0f}", (ano, valor), textcoords="offset points",
                      xytext=(0, 9), ha="center", fontsize=8.5, color=TINTA)
    eixo.set_ylim(0, max(internacoes) * 1.18)
    eixo.set_xticks(anos)
    eixo.yaxis.set_major_formatter(milhar)
    eixo.set_ylabel("Internações")
    eixo.set_title("Internações de crianças de 0 a 9 anos por agressões (CID-10 X85–Y09)\nBrasil, 2015 a 2025 — SIH/SUS",
                   fontsize=12, fontweight="bold", loc="left")
    eixo.legend(frameon=False, loc="lower left")
    for lado in ("top", "right"):
        eixo.spines[lado].set_visible(False)
    salvar(figura, "serie_agressoes.png")

    figura, eixo = plt.subplots(figsize=(9, 3.4))
    eixo.bar(anos, obitos, color=AZUL, width=0.62)
    for ano, valor in zip(anos, obitos):
        eixo.annotate(f"{valor:.0f}", (ano, valor), textcoords="offset points",
                      xytext=(0, 4), ha="center", fontsize=8.5)
    eixo.set_ylim(0, max(obitos) * 1.25)
    eixo.set_xticks(anos)
    eixo.set_ylabel("Óbitos na internação")
    eixo.set_title("Óbitos durante a internação por agressões, 0 a 9 anos",
                   fontsize=12, fontweight="bold", loc="left")
    for lado in ("top", "right"):
        eixo.spines[lado].set_visible(False)
    salvar(figura, "obitos_por_ano.png")


def grafico_faixas() -> None:
    linhas = ler("agressoes_faixa_por_ano.csv")
    anos = [int(a) for a in linhas[0][1:-1]]
    cores = [CORAL, AMBAR, AZUL]
    rotulos = ["Menor de 1 ano", "1 a 4 anos", "5 a 9 anos"]
    figura, eixo = plt.subplots(figsize=(9, 4.2))
    base = [0] * len(anos)
    for linha, cor, rotulo in zip(linhas[1:-1], cores, rotulos):
        valores = [int(v) for v in linha[1:-1]]
        eixo.bar(anos, valores, bottom=base, color=cor, width=0.66, label=rotulo)
        base = [b + v for b, v in zip(base, valores)]
    eixo.set_xticks(anos)
    eixo.yaxis.set_major_formatter(milhar)
    eixo.set_ylabel("Internações")
    eixo.set_title("A idade da criança internada por agressões\nO bebê que ainda não anda não se machuca sozinho",
                   fontsize=12, fontweight="bold", loc="left")
    eixo.legend(frameon=False, ncol=3, loc="upper center", bbox_to_anchor=(0.5, -0.13))
    for lado in ("top", "right"):
        eixo.spines[lado].set_visible(False)
    salvar(figura, "faixas_etarias.png")


def grafico_categorias() -> None:
    nomes = {
        "X99": "Objeto cortante ou penetrante",
        "Y03": "Impacto de veículo a motor",
        "Y08": "Outros meios especificados",
        "Y09": "Meios não especificados",
        "Y04": "Força corporal",
        "Y00": "Objeto contundente",
        "Y05": "Agressão sexual por força física",
        "X93": "Arma de fogo de mão",
        "Y07": "Outras síndromes de maus-tratos",
        "X98": "Vapor, água, gases ou objetos quentes",
        "Y06": "Negligência e abandono",
    }
    linhas = ler("categorias.csv")[1:-1]
    pares = sorted(((l[0][:3], int(l[1])) for l in linhas), key=lambda p: -p[1])[:10]
    total = sum(int(l[1]) for l in linhas)
    rotulos = [f"{nomes.get(codigo, codigo)} ({codigo})" for codigo, _ in pares][::-1]
    valores = [valor for _, valor in pares][::-1]
    cores = [CORAL if r.startswith(("Outras síndromes", "Negligência")) else AZUL for r in rotulos]
    figura, eixo = plt.subplots(figsize=(9, 4.6))
    eixo.barh(rotulos, valores, color=cores, height=0.62)
    for i, valor in enumerate(valores):
        eixo.annotate(f"{valor:,} ({valor / total * 100:.1f}%)".replace(",", "."),
                      (valor, i), textcoords="offset points", xytext=(6, 0),
                      va="center", fontsize=9)
    eixo.set_xlim(0, max(valores) * 1.28)
    eixo.xaxis.set_major_formatter(milhar)
    eixo.set_xlabel("Internações, 2015 a 2025 (com atendimentos de 2014 processados no período)")
    eixo.set_title("Como a agressão foi registrada na internação\nMaus-tratos e negligência são só uma fração do registro",
                   fontsize=12, fontweight="bold", loc="left")
    eixo.grid(axis="y", visible=False)
    for lado in ("top", "right"):
        eixo.spines[lado].set_visible(False)
    salvar(figura, "categorias.png")


def grafico_comparacao() -> None:
    linhas = ler("comparacao_por_ano.csv")
    anos = [int(a) for a in linhas[0][1:-1]]
    dados = {l[0]: [int(v) for v in l[1:-1]] for l in linhas[1:-1]}
    quedas = dados["W00-W19 Quedas"]
    indeterminada = dados["Y10-Y34 Eventos cuja intenção é indeterminada"]
    agressoes = dados["X85-Y09 Agressões"]
    figura, (eixo1, eixo2) = plt.subplots(1, 2, figsize=(9, 3.8),
                                          gridspec_kw={"width_ratios": [1.6, 1]})
    eixo1.plot(anos, quedas, color=VERDE, linewidth=2.4, marker="o", markersize=4, label="Quedas")
    eixo1.plot(anos, indeterminada, color=CINZA, linewidth=2.4, marker="o", markersize=4,
               label="Intenção indeterminada")
    eixo1.yaxis.set_major_formatter(milhar)
    eixo1.set_xticks(anos[::2])
    eixo1.set_title("Quedas e intenção indeterminada", fontsize=11, fontweight="bold", loc="left")
    eixo1.legend(frameon=False, fontsize=9)
    eixo2.plot(anos, agressoes, color=CORAL, linewidth=2.4, marker="o", markersize=4)
    eixo2.fill_between(anos, agressoes, color=CORAL, alpha=0.10)
    eixo2.yaxis.set_major_formatter(milhar)
    eixo2.set_xticks(anos[::2])
    eixo2.set_title("Agressões", fontsize=11, fontweight="bold", loc="left")
    for eixo in (eixo1, eixo2):
        for lado in ("top", "right"):
            eixo.spines[lado].set_visible(False)
    figura.suptitle("O tamanho do que se registra como agressão, 0 a 9 anos",
                    fontsize=12, fontweight="bold", x=0.02, ha="left")
    salvar(figura, "comparacao.png")


def grafico_perfil() -> None:
    sexo = ler("por_sexo.csv")[1:-1]
    raca = ler("por_cor_raca.csv")[1:-1]
    total = sum(int(l[1]) for l in sexo)
    figura, (eixo1, eixo2) = plt.subplots(1, 2, figsize=(9, 3.6),
                                          gridspec_kw={"width_ratios": [1, 1.5]})
    rotulos = ["Meninos" if l[0] == "Masc" else "Meninas" for l in sexo]
    valores = [int(l[1]) for l in sexo]
    eixo1.bar(rotulos, valores, color=[AZUL, CORAL], width=0.55)
    for i, valor in enumerate(valores):
        eixo1.annotate(f"{valor / total * 100:.1f}%", (i, valor),
                       textcoords="offset points", xytext=(0, 5), ha="center", fontsize=10)
    eixo1.set_ylim(0, max(valores) * 1.2)
    eixo1.yaxis.set_major_formatter(milhar)
    eixo1.set_title("Sexo", fontsize=11, fontweight="bold", loc="left")

    pares = sorted(((l[0], int(l[1])) for l in raca), key=lambda p: -p[1])
    eixo2.barh([p[0] for p in pares][::-1], [p[1] for p in pares][::-1],
               color=[CINZA if p[0] == "Sem informação" else AZUL for p in pares][::-1], height=0.6)
    for i, (_, valor) in enumerate(pares[::-1]):
        eixo2.annotate(f"{valor / total * 100:.1f}%", (valor, i),
                       textcoords="offset points", xytext=(6, 0), va="center", fontsize=9)
    eixo2.set_xlim(0, max(p[1] for p in pares) * 1.25)
    eixo2.xaxis.set_major_formatter(milhar)
    eixo2.set_title("Cor/raça registrada", fontsize=11, fontweight="bold", loc="left")
    eixo2.grid(axis="y", visible=False)
    for eixo in (eixo1, eixo2):
        for lado in ("top", "right"):
            eixo.spines[lado].set_visible(False)
    figura.suptitle("Quem é a criança internada por agressões",
                    fontsize=12, fontweight="bold", x=0.02, ha="left")
    salvar(figura, "perfil.png")


def grafico_taxas() -> None:
    linhas = ler("taxas_por_uf.csv")[1:-1]
    pares = [(l[0][3:], numero(l[4])) for l in linhas][::-1]
    brasil = numero(ler("taxas_por_uf.csv")[-1][4])
    cores = [CORAL if valor >= 10 else AMBAR if valor >= 5 else AZUL
             for _, valor in pares]
    figura, eixo = plt.subplots(figsize=(9, 7.2))
    eixo.barh([p[0] for p in pares], [p[1] for p in pares], color=cores, height=0.66)
    eixo.axvline(brasil, color=TINTA, linewidth=1.4, linestyle="--")
    eixo.annotate(f"Brasil: {brasil:.2f}".replace(".", ","),
                  (brasil, len(pares) - 0.4), textcoords="offset points",
                  xytext=(6, 0), fontsize=9, fontweight="bold")
    for i, (_, valor) in enumerate(pares):
        eixo.annotate(f"{valor:.2f}".replace(".", ","), (valor, i),
                      textcoords="offset points", xytext=(6, 0),
                      va="center", fontsize=8.5)
    eixo.set_xlim(0, max(p[1] for p in pares) * 1.16)
    eixo.set_xlabel("Internações por agressões por 100 mil crianças de 0 a 9 anos, média anual de 2015 a 2025")
    eixo.set_title("Onde a agressão é registrada, estado a estado\nTaxa por 100 mil crianças de 0 a 9 anos",
                   fontsize=12, fontweight="bold", loc="left")
    eixo.grid(axis="y", visible=False)
    for lado in ("top", "right"):
        eixo.spines[lado].set_visible(False)
    salvar(figura, "taxas_por_uf.png")


def grafico_regioes() -> None:
    internacoes = {l[0]: int(l[1]) for l in ler("por_regiao.csv")[1:-1]}
    populacao = {l[0]: sum(int(v) for v in l[1:])
                 for l in ler("populacao_por_regiao_ano.csv")[1:-1]}
    pares = sorted(((nome[2:], casos / populacao[nome] * 100_000, casos)
                    for nome, casos in internacoes.items()),
                   key=lambda p: -p[1])
    figura, eixo = plt.subplots(figsize=(9, 3.6))
    eixo.bar([p[0] for p in pares], [p[1] for p in pares],
             color=[CORAL, AMBAR, VERDE, AZUL, CINZA], width=0.58)
    for i, (_, taxa, casos) in enumerate(pares):
        rotulo = f"{taxa:.2f}".replace(".", ",") + f"\n({casos:,})".replace(",", ".")
        eixo.annotate(rotulo, (i, taxa), textcoords="offset points", xytext=(0, 5),
                      ha="center", fontsize=9)
    eixo.set_ylim(0, max(p[1] for p in pares) * 1.28)
    eixo.set_ylabel("Por 100 mil crianças/ano")
    eixo.set_title("Taxa por região, com o número de internações entre parênteses",
                   fontsize=12, fontweight="bold", loc="left")
    for lado in ("top", "right"):
        eixo.spines[lado].set_visible(False)
    salvar(figura, "taxas_por_regiao.png")


if __name__ == "__main__":
    grafico_serie()
    grafico_faixas()
    grafico_categorias()
    grafico_comparacao()
    grafico_perfil()
    grafico_taxas()
    grafico_regioes()
