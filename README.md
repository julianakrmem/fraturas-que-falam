# Fraturas que Falam 🦴

**▶ Abrir o painel: https://julianakrmem.github.io/fraturas-que-falam/**

Painel de dados do SUS sobre as internações de crianças de 0 a 9 anos por agressões, com os padrões
radiológicos das fraturas não acidentais e a conduta do médico no pronto-socorro.

Nasceu do artigo **"Fraturas não acidentais na infância: padrões radiológicos sugestivos de
maus-tratos físicos e o papel do médico no pronto-socorro"**, de Juliana Carmem Costa, com a
Dra. Maria Beatriz Cardoso como coautora e orientadora, Menção Honrosa no II Congresso Acadêmico de
Ciências da Saúde Online. DOI: [10.5281/zenodo.25313472](https://doi.org/10.5281/zenodo.25313472)

> **Ferramenta educacional.** Apoia o estudo e o raciocínio clínico, sem substituir o exame, o
> julgamento da equipe nem o protocolo da instituição. Em emergência, ligue 190. Para denunciar
> violência contra criança ou adolescente, Disque 100.

## O que o painel mostra

Dados do SIH/SUS, processados pelo DATASUS, de 2015 a 2025, crianças de 0 a 9 anos, agressões
definidas pelos códigos X85 a Y09 da CID-10:

- **13.732 internações** por agressões no período, média de 1.248 por ano, e **233 óbitos** durante
  a internação (letalidade de 1,7%).
- **1.712 eram bebês com menos de 1 ano.** Crianças com menos de 5 anos somam 52% do total.
- O registro caiu 38% entre 2015 e 2025, inclusive na pandemia. O painel discute por que queda de
  registro não é, por si só, queda de violência.
- **Síndromes de maus-tratos (Y07) e negligência e abandono (Y06) somam só 5,9%** dos registros. O
  resto é codificado pelo meio usado, ou fica sem especificação.
- Para cada internação registrada como agressão, há quase oito registradas como **evento de
  intenção indeterminada** (108.366 no período), além de 363.904 por quedas.
- Meninos são 58,8%; cor/raça está sem informação em 26,7% dos registros.
- Internação média de 4,1 dias, ao custo médio de R$ 966,69 em valores nominais.

E a parte clínica do artigo, em linguagem direta:

- Padrões radiológicos por especificidade: fratura metafisária clássica, costelas posteriores,
  escápula, esterno e processos espinhosos; fraturas múltiplas e em idades diferentes de
  consolidação; e o que só ganha sentido junto com a idade e a mobilidade.
- Sinais de alerta na história e no exame da pele.
- Passo a passo no pronto-socorro: estabilizar, registrar, examinar, levantamento esquelético,
  fundo de olho, notificação ao Conselho Tutelar (ECA, art. 13) e ficha do SINAN, e não dar alta
  para o risco.

## Como reproduzir

```bash
pip install requests pandas matplotlib
python3 coletar_dados.py    # consulta o TabNet do DATASUS e salva as tabelas em dados/
python3 gerar_graficos.py   # gera os gráficos em graficos/
```

A página é um único `index.html`, sem dependências, responsivo e feito para abrir no celular.
Basta abrir o arquivo no navegador.

Detalhe de quem for mexer na coleta: o TabNet é um sistema antigo em latin-1. Os nomes dos campos
têm acento e precisam viajar codificados em latin-1, como o navegador envia. Em UTF-8, ele responde
"Tabela de conversao nao encontrada".

## Método e limites

Fonte: Sistema de Informações Hospitalares do SUS (SIH/SUS), processado pelo DATASUS, base de
Morbidade Hospitalar por Causas Externas, por local de internação, a partir de 2008, consultada no
TabNet em dezembro de 2026. A lesão entra como diagnóstico principal e a causa externa, como
diagnóstico secundário da AIH.

O que este dado não mostra:

- Só entra quem foi internado no SUS. Ambulatório, pronto-socorro sem internação e rede privada
  ficam fora.
- Só entra o que foi codificado como agressão. Subnotificação e codificação imprecisa reduzem o
  número: o registro é o piso, não o teto.
- Atendimentos de um ano podem ser processados no ano seguinte, então os totais por categoria
  incluem uma pequena parcela de 2014.
- Não há, nesta base, o tipo de fratura cruzado com a causa externa.
- Cor/raça está sem informação em 26,7% dos registros, e os valores em reais são nominais.

## Estrutura

```
index.html            ← o painel
coletar_dados.py      ← coleta no TabNet do DATASUS
gerar_graficos.py     ← gráficos a partir dos CSVs
dados/                ← tabelas coletadas, em CSV
graficos/             ← gráficos do painel, em PNG
```

## Roadmap

- Recorte por região e unidade da federação, com taxa por 100 mil crianças usando a população do
  IBGE, para comparar lugares de tamanhos diferentes.
- Série mensal, para ver a sazonalidade e o efeito do calendário escolar.
- Cruzamento com as notificações de violência do SINAN, que enxergam o que não vira internação.
- Versão em inglês, para apresentar fora do Brasil.

## Licença

MIT. Veja [LICENSE](LICENSE).

---

Desenvolvido por **Juliana Carmem Costa**, estudante de Medicina na FAG e de Terapia Ocupacional na
UniFatecie, presidente da LAOT-FAG, com auxílio de IA (Claude). Dados públicos do SIH/SUS via
DATASUS.
