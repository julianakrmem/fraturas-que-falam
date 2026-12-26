"""Coleta de dados do painel Fraturas que Falam.

Consulta o TabNet do DATASUS (Morbidade Hospitalar do SUS por Causas
Externas, por local de internação, a partir de 2008) e salva as tabelas
em CSV, para a análise ser reproduzível: rodar este arquivo de novo
atualiza os dados.

Recorte: internações de crianças de 0 a 9 anos por agressões
(CID-10 X85 a Y09), que incluem negligência e abandono (Y06) e outras
síndromes de maus-tratos (Y07). Para comparação, quedas (W00 a W19) e
eventos de intenção indeterminada (Y10 a Y34).

Fonte: SIH/SUS, processado pelo DATASUS. A causa externa vem do
diagnóstico secundário da AIH; a lesão, do diagnóstico principal.

Uso:  python3 coletar_dados.py
"""

import csv
import html as html_lib
import io
import re
import time
from pathlib import Path

import requests

URL = "http://tabnet.datasus.gov.br/cgi/tabcgi.exe?sih/cnv/fibr.def"
# Mesma base, agregada por unidade da federação, para o recorte por estado
URL_UF = "http://tabnet.datasus.gov.br/cgi/tabcgi.exe?sih/cnv/fiuf.def"
PASTA = Path(__file__).parent / "dados"

# Anos completos analisados. 2026 fica de fora por estar incompleto
# (o TabNet tinha dados até outubro de 2026 na coleta).
ANOS = list(range(2015, 2026))

# Faixa Etária 1 do TabNet: 1 = menor de 1 ano, 2 = 1 a 4 anos, 3 = 5 a 9 anos
CRIANCA = {"SFaixa_Etária_1": ["1", "2", "3"]}

# Grande Grupo de Causas: 4 = X85-Y09 Agressões
AGRESSOES = {**CRIANCA, "SGrande_Grup_Causas": ["4"]}
# Grupo de Causas: 13 = W00-W19 Quedas, 27 = X85-Y09 Agressões,
# 28 = Y10-Y34 Eventos cuja intenção é indeterminada
COMPARACAO = {**CRIANCA, "SGrupo_de_Causas": ["13", "27", "28"]}


def consultar(sessao: requests.Session, linha: str, coluna: str, conteudo: str,
              filtros: dict[str, list[str]], url: str = URL,
              prefixo: str = "fibr") -> list[list[str]]:
    """Faz uma tabulação no TabNet e devolve a tabela como lista de linhas.

    O TabNet é um sistema antigo em latin-1: os nomes dos campos têm
    acento e precisam viajar codificados em latin-1, como o navegador
    envia. Em UTF-8, ele responde "Tabela de conversao nao encontrada".
    """
    dados = [
        ("Linha", linha),
        ("Coluna", coluna),
        ("Incremento", conteudo),
        ("formato", "prn"),
        ("mostre", "Mostra"),
    ]
    dados += [("Arquivos", f"{prefixo}{ano % 100:02d}{mes:02d}.dbf")
              for ano in ANOS for mes in range(1, 13)]
    for campo, valores in filtros.items():
        dados += [(campo, valor) for valor in valores]

    corpo = "&".join(
        f"{requests.utils.quote(chave, encoding='latin-1')}="
        f"{requests.utils.quote(valor, encoding='latin-1')}"
        for chave, valor in dados
    )
    resposta = sessao.post(
        url, data=corpo.encode("latin-1"),
        headers={"Content-Type": "application/x-www-form-urlencoded"}, timeout=600)
    resposta.raise_for_status()
    texto = resposta.content.decode("latin-1")

    bloco = re.search(r"<pre>(.*?)</pre>", texto, re.S | re.I)
    if not bloco:
        raise RuntimeError(f"TabNet não devolveu tabela para {linha} x {coluna}")
    return [
        [html_lib.unescape(celula).strip().strip('"') for celula in linha_csv]
        for linha_csv in csv.reader(io.StringIO(bloco.group(1).strip()), delimiter=";")
        if any(celula.strip() and celula.strip() != "&" for celula in linha_csv)
    ]


def salvar(nome: str, linhas: list[list[str]]) -> None:
    PASTA.mkdir(exist_ok=True)
    with (PASTA / nome).open("w", newline="", encoding="utf-8") as arquivo:
        csv.writer(arquivo).writerows(linhas)
    print(f"{nome}: {len(linhas)} linhas")


def main() -> None:
    sessao = requests.Session()
    sessao.headers["User-Agent"] = "Fraturas que Falam (projeto educacional)"

    consultas = [
        # Série histórica das agressões e comparação com quedas
        ("agressoes_por_ano.csv", "Ano_atendimento", "--Não-Ativa--", "Internações", AGRESSOES),
        ("obitos_por_ano.csv", "Ano_atendimento", "--Não-Ativa--", "Óbitos", AGRESSOES),
        ("comparacao_por_ano.csv", "Grupo_de_Causas", "Ano_atendimento", "Internações", COMPARACAO),
        # Idade: o coração do artigo
        ("agressoes_por_faixa.csv", "Faixa_Etária_1", "--Não-Ativa--", "Internações", AGRESSOES),
        ("agressoes_faixa_por_ano.csv", "Faixa_Etária_1", "Ano_atendimento", "Internações", AGRESSOES),
        ("obitos_por_faixa.csv", "Faixa_Etária_1", "--Não-Ativa--", "Óbitos", AGRESSOES),
        # Como a agressão foi registrada, categoria a categoria
        ("categorias.csv", "Categorias_Causas", "--Não-Ativa--", "Internações", AGRESSOES),
        # Perfil da criança
        ("por_sexo.csv", "Sexo", "--Não-Ativa--", "Internações", AGRESSOES),
        ("por_cor_raca.csv", "Cor/raça", "--Não-Ativa--", "Internações", AGRESSOES),
        # Gravidade e custo
        ("permanencia_media_por_ano.csv", "Ano_atendimento", "--Não-Ativa--", "Média_permanência", AGRESSOES),
        ("valor_medio_por_ano.csv", "Ano_atendimento", "--Não-Ativa--", "Valor_médio_intern", AGRESSOES),
        ("taxa_mortalidade_por_ano.csv", "Ano_atendimento", "--Não-Ativa--", "Taxa_mortalidade", AGRESSOES),
    ]

    for nome, linha, coluna, conteudo, filtros in consultas:
        salvar(nome, consultar(sessao, linha, coluna, conteudo, filtros))
        time.sleep(2)  # gentileza com o servidor público

    # Recorte geográfico, na base agregada por unidade da federação
    for nome, linha, coluna, conteudo, filtros in [
        ("por_regiao.csv", "Região", "--Não-Ativa--", "Internações", AGRESSOES),
        ("por_uf.csv", "Unidade_da_Federação", "--Não-Ativa--", "Internações", AGRESSOES),
        ("por_uf_por_ano.csv", "Unidade_da_Federação", "Ano_atendimento", "Internações", AGRESSOES),
        ("obitos_por_uf.csv", "Unidade_da_Federação", "--Não-Ativa--", "Óbitos", AGRESSOES),
    ]:
        salvar(nome, consultar(sessao, linha, coluna, conteudo, filtros,
                               url=URL_UF, prefixo="fiuf"))
        time.sleep(2)


if __name__ == "__main__":
    main()
