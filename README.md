# Hábitos e desempenho de estudantes

Dos 1.000 estudantes, 280 tiraram menos de 60 pontos.<br>
O tempo de estudo foi o hábito com a associação mais forte com a nota.<br>
Com 150 vagas de tutoria, quem a coordenação deve chamar primeiro?

## O app em três telas

### Visão geral

![Distribuição das notas e relação entre hábitos e desempenho](docs/imagens/visao-geral.png)

### Priorizar apoio

![Simulação da escolha de alunos para as vagas de tutoria](docs/imagens/priorizar-apoio.png)

### Estimar nota

![Estimativa de nota a partir dos hábitos de um aluno](docs/imagens/estimar-nota.png)

## Respostas ao enunciado

| Tarefa ou pergunta | Resposta | Onde conferir |
|---|---|---|
| 1. Exploração | A base tem 1.000 alunos e 16 colunas: um código, 9 medidas numéricas e 6 categorias. A nota média é 69,6, com 280 alunos abaixo de 60 e 48 no teto de 100. Só a escolaridade dos pais tem valores ausentes (91). Os 8 testes de qualidade passaram sem falhas. | [1. Diagnóstico da base](notebooks/analise.ipynb#1.-Diagn%C3%B3stico-da-base) e [testes em SQL](sql/03_qualidade.sql) |
| 2. Engenharia de dados | Preservamos os 91 casos sem informação sobre a escolaridade dos pais. Criamos 6 colunas com o tempo total de entretenimento e as faixas de estudo, saúde mental, entretenimento, sono e nota. | [Tratamento](sql/01_staging.sql) e [variáveis derivadas](sql/02_analitico.sql) |
| 3. Análise estatística | O estudo teve a maior correlação com a nota tanto pelo método de Pearson (0,83) quanto pelo de Spearman (0,81). | [2. Correlações com a nota](notebooks/analise.ipynb#2.-Qual-h%C3%A1bito-tem-a-rela%C3%A7%C3%A3o-mais-forte-com-a-nota?) |
| 4. Aplicação prática | Na simulação com 150 vagas, a coordenação alcançou 125 alunos abaixo de 60 pela regra de estudo ou 150 pela ordem das menores notas estimadas. | [Aba Priorizar apoio](app/app.py#L182) |
| 5. Visualização | O mapa de correlações e o gráfico de pontos destacam a relação entre estudo e nota. O gráfico de caixas compara as notas em 3 faixas de entretenimento. | [2. Mapa e dispersão](notebooks/analise.ipynb#2.-Qual-h%C3%A1bito-tem-a-rela%C3%A7%C3%A3o-mais-forte-com-a-nota?) e [4. Gráfico de caixas](notebooks/analise.ipynb#4.-Como-as-notas-variam-com-o-entretenimento?) |
| Quais hábitos mais afetam as notas? | Estudo (0,83) e saúde mental (0,32) têm as maiores associações positivas. O entretenimento apresenta a maior associação negativa (−0,24). | [9. Conclusões e recomendações](notebooks/analise.ipynb#9.-Conclus%C3%B5es-e-recomenda%C3%A7%C3%B5es) |
| Que recomendações práticas surgem dos dados? | Para uma regra fácil de explicar, convide quem estuda menos de 2 h por dia. Para preencher as vagas, comece pelas menores notas estimadas. | [5. Quem atender com 150 vagas?](notebooks/analise.ipynb#5.-Quem-atender-com-150-vagas?) |
| Há diferenças entre grupos (ex.: gênero, saúde mental, etc.)? | Por gênero, quase nenhuma: as médias variam de 69,37 a 70,65. Por saúde mental, sim: a média do grupo com saúde mental alta supera a do grupo com saúde mental baixa em 12,98 pontos. | [6. Médias por grupo](notebooks/analise.ipynb#6.-Em-quais-grupos-as-m%C3%A9dias-ficam-pr%C3%B3ximas?) e [3. Saúde mental](notebooks/analise.ipynb#3.-A-diferen%C3%A7a-por-sa%C3%BAde-mental-aparece-na-mesma-faixa-de-estudo?) |

[Ver o notebook no nbviewer](https://nbviewer.org/github/MateusPerazzo/analise-habitos-estudantes/blob/main/notebooks/analise.ipynb) (os gráficos interativos aparecem lá; no GitHub, o notebook mostra só as tabelas e os textos).

## Três resultados da análise

### 1. O tempo de estudo tem a relação mais forte com a nota

No mapa, valores próximos de 1 indicam que as duas medidas tendem a crescer juntas. Valores próximos de −1 indicam que uma tende a cair quando a outra cresce.

![Mapa de correlações com destaque para estudo e nota, com 0,83](docs/imagens/mapa-correlacao.png)

Entretenimento é a soma de redes sociais e Netflix. Por isso, tem correlação alta com as duas (0,74 e 0,68).

A média foi de **39,23** entre os alunos que estudam menos de 1 h por dia e de **97,39** entre os que estudam 6 h ou mais. Cada ponto do gráfico representa um aluno.

![Notas individuais e médias por faixa de estudo diário](docs/imagens/estudo-nota.png)

### 2. A diferença por saúde mental aparece mesmo com tempo de estudo parecido

Entre quem estuda de 3 a menos de 4 h por dia, a nota média foi de 62,26 no grupo de saúde mental baixa e de 75,65 no de alta. A diferença de **13,39 pontos** sugere que vale incluir uma conversa sobre bem-estar na tutoria.

### 3. Quem passa mais tempo em redes sociais e Netflix tem média menor

Com menos de 3 h diárias de entretenimento, a média foi de 76,53. Com 6 h ou mais, foi de 63,80. A diferença de **12,73 pontos** pode orientar uma conversa sobre como o aluno divide o tempo entre estudo e lazer.

![Distribuição das notas por tempo diário de entretenimento](docs/imagens/boxplot-entretenimento.png)

Cada caixa mostra a metade central das notas do grupo. A linha dentro dela marca a mediana, que divide as notas ordenadas ao meio.

## Aplicação prática

A coordenação de uma escola ou faculdade pode usar o app para decidir quem chamar primeiro para a tutoria. Na aba **Priorizar apoio**, ela escolhe quantas vagas tem e qual nota define risco. Na simulação, consideramos em risco quem tirou menos de 60.

- **Menos de 2 h de estudo por dia** seleciona 133 alunos e deixa 17 vagas livres. Dos 280 em risco, 125 entram na lista e 155 ficam de fora.
- **Ordem pela nota estimada** preenche as 150 vagas a partir da menor estimativa. A lista inclui 150 alunos em risco e deixa 130 de fora.

Essa simulação inclui alunos usados para ajustar o modelo. Para comparar as estratégias, separamos **200 alunos que ficaram fora do treino** e mantivemos vagas para 15% deles. Nesse conjunto, 51 alunos tiraram menos de 60.

| Estratégia com 30 vagas | Selecionados | Em risco entre os selecionados (acerto) | Parcela dos 51 em risco alcançada (cobertura) | Vagas livres |
|---|---:|---:|---:|---:|
| Menos de 2 h de estudo | 25 | 24 de 25 (96%) | 47,06% | 5 |
| Menores notas estimadas | 30 | 30 de 30 (100%) | 58,82% | 0 |

A ordem por nota estimada alcançou 6 alunos em risco a mais no teste. **Os dados são provavelmente sintéticos**, o que pode explicar o acerto tão alto. O ganho pode ser menor em uma turma real.

A coordenação pode baixar a lista de alunos em CSV, um arquivo que abre em planilhas. Na regra simples, a coluna "Dentro das vagas" indica quem cabe no limite escolhido. A lista aponta quem pode precisar de apoio. É preciso conversar com cada aluno para entender o motivo.

### Como aplicar a ideia na Klubi

Em um consórcio, a equipe de atendimento pode ter menos horários de contato do que clientes em risco de atrasar a parcela. Com dados próprios, a Klubi poderia comparar uma regra simples com uma fila ordenada pelo risco estimado de atraso. Para o mesmo limite diário de contatos, a equipe mediria quantos clientes que depois atrasaram a parcela apareceram em cada lista.

## Arquitetura

```text
CSV original (data/raw)        <- nunca é alterado
      |
      v
Staging (sql/01_staging.sql)   <- tipos, categorias padronizadas, Yes/No -> booleano, "None" tratado
      |
      v
Analítico (sql/02_analitico.sql) <- uma linha por aluno + variáveis derivadas (faixas, entretenimento)
      |                ^
      |      Qualidade (sql/03_qualidade.sql): testes que precisam dar zero
      v
src/ (Python)  <- carrega os dados pelo SQL e guarda os cálculos usados nos dois lados
      |--> notebooks/analise.ipynb  (análise estatística e narrativa)
      +--> app/app.py               (Streamlit)
```

O DuckDB monta o banco em memória. A etapa de preparação (`staging`) padroniza os dados antes dos cálculos. O app e o notebook usam as mesmas [métricas](src/metricas.py) e os mesmos [gráficos](src/graficos.py).

A base contém uma linha por aluno, sem histórico de provas. Um modelo estrela separaria os resultados e as características dos alunos em tabelas relacionadas. Aqui isso exigiria juntar tabelas para recuperar informações que já aparecem uma única vez por aluno.

## Decisões de tratamento

- Mantivemos os 91 valores `None` de escolaridade dos pais como "Não informado". Após o tratamento, nenhum campo ficou nulo.
- Preservamos os 22 alunos com valores extremos porque os valores são plausíveis.
- Mantivemos as 48 notas iguais a 100, o máximo permitido.
- Nas faixas de horas, o limite inferior entra no grupo e o superior entra no seguinte.

O [dicionário de dados](docs/dicionario-de-dados.md) detalha os campos e o [registro de decisões](docs/DECISOES.md) traz os motivos das escolhas.

## Método estatístico

Pearson mede a intensidade e a direção de uma relação linear. Spearman compara a posição dos alunos quando ordenados por cada variável. Para categorias como gênero, comparamos as médias dos grupos.

A média de quem estuda de 3 a menos de 4 h superou em **9,75 pontos** a de quem estuda de 2 a menos de 3 h. Para estimar a incerteza, repetimos 10.000 sorteios dentro de cada grupo, permitindo que o mesmo aluno aparecesse mais de uma vez por sorteio. Esse método, chamado *bootstrap*, produziu um intervalo de confiança de 95% de **7,90 a 11,59 pontos** para a diferença.

A aba **Estimar nota** usa regressão linear, um modelo que combina seis medidas com pesos ajustados nos 800 alunos de treino. Entram no cálculo estudo, saúde mental, entretenimento, sono, exercício e presença nas aulas.

Nos 200 alunos de teste, a distância média entre a previsão e a nota real foi de **4,12 pontos**. Prever a média do treino para todos resultou em erro médio de **12,38 pontos**. Calculamos os erros antes de limitar a estimativa individual do app à escala de 0 a 100.

## Como rodar

Abra o terminal na pasta que contém `rodar_tudo.py`. O [CSV](data/raw/habitos_e_desempenho_estudantil.csv) já acompanha o projeto. Use Python 3.12 e uma conexão à internet para instalar os pacotes.

### Windows (PowerShell)

Use uma pasta com caminho curto, por exemplo `C:\projetos\klubi`. Se aparecer `WinError 206` durante a instalação, o caminho de algum arquivo ultrapassou o limite do Windows. Copie o projeto sem a pasta `.venv` para um caminho mais curto e repita os passos.

1. `py -3.12 --version` mostra `Python 3.12.x`.
2. `py -3.12 -m venv .venv` cria a pasta `.venv` com o ambiente isolado do projeto.
3. `.\.venv\Scripts\Activate.ps1` ativa o ambiente e o terminal passa a indicar `(.venv)`.
4. `pip install -r requirements.txt` instala os pacotes nas versões indicadas.
5. `python rodar_tudo.py` atualiza o notebook e mostra `8 de 8 OK` e `76 passed` no resumo.
6. `python -m streamlit run app/app.py` mostra o endereço local do app, normalmente `http://localhost:8501`.

### Mac/Linux

1. `python3.12 --version` mostra `Python 3.12.x`.
2. `python3.12 -m venv .venv` cria a pasta `.venv` com o ambiente isolado do projeto.
3. `source .venv/bin/activate` ativa o ambiente e o terminal passa a indicar `(.venv)`.
4. `pip install -r requirements.txt` instala os pacotes nas versões indicadas.
5. `python rodar_tudo.py` atualiza o notebook e mostra `8 de 8 OK` e `76 passed` no resumo.
6. `python -m streamlit run app/app.py` mostra o endereço local do app, normalmente `http://localhost:8501`.

Abra o endereço indicado para ver as três abas. Para encerrar o app, pressione `Ctrl+C` no terminal.

Com o ambiente ainda ativo, execute `python -m jupyter notebook notebooks/analise.ipynb`. O navegador abre a análise com as tabelas já calculadas. Os gráficos interativos precisam de internet para carregar a biblioteca Plotly.

## Para quem for rodar com IA

Execute apenas o início correspondente ao sistema e continue na parte comum. Pare se algum comando falhar.

```text
# Windows (PowerShell)
py -3.12 --version
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1

# Mac/Linux
python3.12 --version
python3.12 -m venv .venv
source .venv/bin/activate

# Parte comum aos dois sistemas
pip install -r requirements.txt
python rodar_tudo.py
python -m streamlit run app/app.py
# Após encerrar o app com Ctrl+C
python -m jupyter notebook notebooks/analise.ipynb
```

Confira o resumo de `python rodar_tudo.py` antes de abrir o app.

```text
=== Resumo ===
Alunos carregados: 1000
Testes de qualidade dos dados: 8 de 8 OK
Testes automáticos: 76 passed
Notebook executado: notebooks/analise.ipynb
Para abrir o app: python -m streamlit run app/app.py
```

## Limitações

As associações observadas não demonstram causa e efeito. O teto de 100 pode esconder diferenças entre os melhores resultados. A base não acompanha os alunos ao longo do tempo, então não permite avaliar se a tutoria melhorou as notas.

## Próximos passos

Validar o corte de 60 e comparar as duas estratégias em uma nova turma antes de oferecer as vagas. Revisar os casos que ficaram de fora e acompanhar as notas após a tutoria.

## Fonte dos dados

O arquivo `habitos_e_desempenho_estudantil.csv` vem do [enunciado do desafio de Analytics Engineer da Klubi](https://github.com/somosbro/data-analysis-challenge-klubi).

## Quem participou

- **Mateus (autor):** tomou todas as decisões e revisou cada etapa antes do commit.
- **Claudete:** assistente de IA do Mateus, um agente baseado no Claude (Anthropic) que roda no Orca. Ela acompanha o Mateus na busca pelo primeiro estágio: conhece o perfil dele, os projetos e os processos seletivos em andamento, e acompanhou o processo da Klubi desde a primeira conversa. Neste case, ela organizou o planejamento com ele, conferiu os números no CSV, coordenou a execução e revisou o resultado.
- **Codex (GPT-6.3-Astra, da OpenAI):** outra IA. Fez a primeira análise da base e escreveu o código seguindo o plano de tarefas.
