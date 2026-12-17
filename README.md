# Hábitos e desempenho de estudantes

Case técnico de Analytics Engineer (estágio) da Klubi. Analisamos os hábitos e as notas de 1.000 estudantes e construímos um app que aponta, antes da prova, quais alunos mais precisam de tutoria.

[Ver a análise completa (nbviewer)](https://nbviewer.org/github/MateusPerazzo/analise-habitos-estudantes/blob/main/notebooks/analise.ipynb) · [Ver o app](#aplicação-prática) · [Como rodar](#como-rodar)

## O problema

Uma escola tem poucas vagas de tutoria e muitos alunos em risco. Quando a nota da prova sai, já é tarde: o aluno já foi mal. A pergunta que a coordenação precisa responder é outra: **quem chamar primeiro, antes da prova, para que a tutoria chegue a tempo?**

## A solução

Usamos esta base, uma turma que já fez a prova, para aprender como os hábitos se ligam à nota. Com isso, o app estima a nota de um aluno só pelos hábitos dele: horas de estudo, saúde mental, tempo em redes sociais e Netflix, sono, exercício e frequência às aulas.

Na turma seguinte, a escola coleta esses hábitos no início do período. O app monta a lista de quem tende a ficar abaixo de 60, começando pelos casos mais graves, e a coordenação baixa a lista pronta para chamar os alunos.

**Como sabemos que funciona.** Nesta base, 280 dos 1.000 alunos tiraram menos de 60. Escolher pela nota real seria fácil, mas não ajudaria uma turma que ainda não fez a prova. Por isso, usamos as notas só como gabarito: o app estimou a nota de cada aluno sem ver a nota dele, e depois conferimos se a lista acertou.

## Os resultados

Repetimos o teste 200 vezes, sempre com alunos que o modelo não tinha visto, e com 30 vagas de tutoria em cada rodada:

| Como escolher os alunos | Alunos que realmente precisavam, entre os 30 chamados (média) |
|---|---:|
| **Pela nota estimada (nossa recomendação)** | **29,7** |
| Quem estuda menos primeiro | 27,0 |
| Só quem estuda menos de 2 h por dia | 24,5 |

Na prática, quase toda vaga vai para quem precisa. A vantagem se manteve com outros cortes de nota (50, 60 e 70) e outras quantidades de vagas. O app também acerta a nota com folga: em 9 de cada 10 alunos, a estimativa errou por no máximo 8 pontos.

## O que os dados mostram

- **Estudo é o hábito que mais pesa.** Quem estuda menos de 1 h por dia tirou em média 39,2. Quem estuda 6 h ou mais tirou 97,4.
- **Saúde mental faz diferença mesmo entre quem estuda o mesmo tanto.** Entre alunos que estudam de 3 a 4 h por dia, quem avalia a saúde mental como alta tirou 13,4 pontos a mais.
- **Muito tempo em redes sociais e Netflix vem junto com nota menor.** Quem soma menos de 3 h por dia tirou 12,7 pontos a mais do que quem soma 6 h ou mais.
- **Gênero, dieta, internet, trabalho e escolaridade dos pais quase não mudam a nota.** As médias ficam todas entre 68 e 71.

**Recomendações para a coordenação:**

1. Chame para a tutoria os alunos com as menores notas estimadas, até preencher as vagas.
2. Na tutoria, inclua uma conversa sobre bem-estar, porque a saúde mental pesa na nota.
3. Converse sobre como o aluno divide o tempo entre estudo e lazer.

Esses resultados mostram relação, não causa. Estudar mais vem junto com nota maior, mas a base não prova que um provoca o outro.

### O que os dados mostram em gráficos

No mapa, valores próximos de 1 indicam que as duas medidas crescem juntas. Valores próximos de −1 indicam que uma cai quando a outra cresce. Entretenimento é a soma de redes sociais e Netflix; por isso tem correlação alta com as duas (0,74 e 0,68).

![Mapa de correlações com destaque para estudo e nota, com 0,83](docs/imagens/mapa-correlacao.png)

Cada ponto é um aluno. A linha liga a nota média de cada faixa de estudo, de 39,23 (menos de 1 h por dia) a 97,39 (6 h ou mais).

![Notas individuais e médias por faixa de estudo diário](docs/imagens/estudo-nota.png)

Cada caixa mostra a metade central das notas do grupo, e a linha dentro dela marca a mediana. Com menos de 3 h diárias de entretenimento, a média foi 76,53; com 6 h ou mais, 63,80.

![Distribuição das notas por tempo diário de entretenimento](docs/imagens/boxplot-entretenimento.png)

## Respostas ao enunciado

| Tarefa ou pergunta | Resposta | Onde conferir |
|---|---|---|
| 1. Exploração | São 1.000 alunos e 16 colunas: um código, 9 números e 6 categorias (o tipo de cada uma está no [dicionário de dados](docs/dicionario-de-dados.md)). A nota média foi 69,6 e 280 alunos ficaram abaixo de 60. Só a escolaridade dos pais tem valores ausentes (91). Os 13 testes de qualidade passaram. | [Os dados e como tratamos](#os-dados-e-como-tratamos), [1. Diagnóstico da base](https://nbviewer.org/github/MateusPerazzo/analise-habitos-estudantes/blob/main/notebooks/analise.ipynb#1.-Diagn%C3%B3stico-da-base) e [testes em SQL](sql/03_qualidade.sql) |
| 2. Engenharia de dados | Os 91 valores ausentes ficaram numa categoria própria, porque o `None` pode querer dizer "nenhuma escolaridade" ou "não informado". Criamos 6 variáveis, como o tempo total em redes sociais e Netflix e as faixas de estudo, para comparar grupos. | [Para que servem as variáveis](#para-que-servem-as-6-variáveis-derivadas), [tratamento](sql/01_staging.sql) e [variáveis derivadas](sql/02_analitico.sql) |
| 3. Análise estatística | O estudo é o hábito mais ligado à nota (correlação de 0,83, numa escala de −1 a 1). O tempo em redes sociais e Netflix é o que mais pesa contra (−0,24). | [2. Correlações com a nota](https://nbviewer.org/github/MateusPerazzo/analise-habitos-estudantes/blob/main/notebooks/analise.ipynb#2.-Qual-h%C3%A1bito-tem-a-rela%C3%A7%C3%A3o-mais-forte-com-a-nota?) |
| 4. Aplicação prática | Um app para a coordenação decidir quem chamar primeiro para a tutoria, antes da prova. Com 30 vagas, a lista pela nota estimada acertou em média 29,7 alunos que precisavam de apoio, contra 27,0 e 24,5 das regras simples. | [Aplicação prática](#aplicação-prática) |
| 5. Visualização | O app é o painel interativo (dashboard). O notebook e este README trazem o mapa de correlações, o gráfico de estudo e nota e a comparação de notas por faixa de entretenimento. | [Aplicação prática](#aplicação-prática), [O que os dados mostram em gráficos](#o-que-os-dados-mostram-em-gráficos) |
| Quais hábitos mais afetam as notas? | Estudo, de longe. Depois, saúde mental (a favor) e tempo em redes sociais e Netflix (contra). | [O que os dados mostram](#o-que-os-dados-mostram) |
| Que recomendações práticas surgem dos dados? | Chamar primeiro quem tem a menor nota estimada e, na tutoria, conversar sobre bem-estar e sobre a divisão do tempo entre estudo e lazer. | [O que os dados mostram](#o-que-os-dados-mostram) |
| Há diferenças entre grupos (ex.: gênero, saúde mental, etc.)? | Por gênero, não: as médias vão de 69,4 a 70,7, e o teste estatístico indica que a variação é acaso (p = 0,87). Por saúde mental, sim: quem avalia a própria saúde mental como alta tira em média 13,0 pontos a mais, e essa diferença não é acaso (p < 0,001). | [6. Diferenças entre grupos](https://nbviewer.org/github/MateusPerazzo/analise-habitos-estudantes/blob/main/notebooks/analise.ipynb#6.-H%C3%A1-diferen%C3%A7as-entre-grupos?) |

## Aplicação prática

O app tem três telas.

**Visão geral:** como as notas se distribuem e quantos alunos ficaram abaixo do corte.

![Distribuição das notas e relação entre hábitos e desempenho](docs/imagens/visao-geral.png)

**Priorizar apoio:** a coordenação informa quantas vagas tem e qual nota considera risco. O app monta a lista de quem chamar, mostra quantos alunos em risco ela alcança e permite baixar a lista. A lista não mostra gênero nem escolaridade dos pais, para que a escolha não dependa disso.

![Simulação da escolha de alunos para as vagas de tutoria](docs/imagens/priorizar-apoio.png)

Há três formas de montar a lista, para a coordenação comparar:

- **Pela nota estimada:** começa por quem tem a menor nota prevista. É a que mais acerta.
- **Quem estuda menos primeiro:** usa só as horas de estudo. Fácil de explicar.
- **Regra simples:** chama quem estuda menos de 2 h por dia, até o limite de vagas.

**Estimar nota:** a coordenação ajusta os hábitos de um aluno e vê a nota prevista, com o erro esperado.

![Estimativa de nota a partir dos hábitos de um aluno](docs/imagens/estimar-nota.png)

A lista aponta quem precisa de atenção, mas não diz o motivo. Por isso, a recomendação é sempre conversar com o aluno.

### Como aplicar a ideia na Klubi

Em um consórcio, a equipe de atendimento costuma ter menos horários de contato do que clientes em risco de atrasar a parcela. A mesma lógica vale: com o histórico de pagamentos, a Klubi poderia estimar quem tende a atrasar e chamar esses clientes antes do atraso. Para saber se vale a pena, a equipe compararia, com o mesmo limite de contatos por dia, quantos clientes que depois atrasaram estavam na lista do modelo e na de uma regra simples.

## Como pensamos

- **Agir antes da prova.** Quando a nota sai, já é tarde para a tutoria evitar o resultado ruim. Por isso a escolha usa só os hábitos, que a escola pode coletar no início do período. A nota real desta base serve apenas de gabarito.
- **Corte de 60 e 150 vagas como ponto de partida.** São 15% da turma, de propósito menos que os 280 alunos em risco: quando não há vaga para todos, a ordem de escolha importa. A [tabela de sensibilidade](https://nbviewer.org/github/MateusPerazzo/analise-habitos-estudantes/blob/main/notebooks/analise.ipynb#Sensibilidade-ao-corte-e-%C3%A0s-vagas) mostra que o resultado se mantém com cortes de 50 e 70 e com 10% ou 20% de vagas.
- **Comparar com regras simples.** Uma regra simples é mais fácil de explicar. Comparar as três formas mostra quanto a estimativa acrescenta de verdade.
- **Dados organizados em camadas no SQL.** Preparação, análise e testes de qualidade, para que qualquer pessoa refaça o caminho a partir do arquivo original. Os motivos de cada escolha estão em [decisões](docs/DECISOES.md).

## Limites

- **Os dados parecem simulados.** Os hábitos quase não se relacionam entre si, mas juntos explicam 90% das notas, o que é raro em dados reais. E 48 alunos tiraram exatamente 100. O app mostra o método; numa escola real, os números exatos devem mudar.
- **Relação não é causa.** A base mostra o que acontece junto, não o que provoca o quê.
- **A coleta antes da prova é uma suposição.** O arquivo não registra quando os hábitos foram coletados.
- **Ainda não sabemos se a tutoria melhora a nota.** Para isso, é preciso acompanhar os alunos depois.

## Próximos passos

Testar o app com uma turma real antes de distribuir as vagas, conferir os alunos que ficaram de fora e acompanhar as notas depois da tutoria para medir o efeito.

---

## Detalhes técnicos

Esta parte é para quem quer conferir como o projeto foi construído.

### Mapa do repositório

- [data/raw/](data/raw/) contém o CSV original.
- [sql/](sql/) prepara os dados, cria as variáveis e verifica a qualidade.
- [src/](src/) reúne os cálculos e gráficos usados pelo notebook e pelo app.
- [notebooks/](https://nbviewer.org/github/MateusPerazzo/analise-habitos-estudantes/blob/main/notebooks/analise.ipynb) apresenta a análise com tabelas e gráficos interativos.
- [app/](app/) contém o app de priorização e estimativa de nota.
- [.streamlit/](.streamlit/) configura a aparência do app.
- [tests/](tests/) verifica os dados, os cálculos e as telas.
- [docs/](docs/) contém as [decisões e seus motivos](docs/DECISOES.md), o [dicionário de dados](docs/dicionario-de-dados.md) e as [imagens](docs/imagens/).

### Os dados e como tratamos

Cada linha representa um aluno. As notas vão de 18,4 a 100, com média de 69,6. A faixa mais comum, de 70 a menos de 80 pontos, reúne 234 alunos.

O valor `None` aparece 91 vezes na escolaridade dos pais. Pode significar "nenhuma escolaridade" ou "não informado", então mantivemos esses casos numa categoria separada, com o rótulo "Não informado". A escolaridade dos pais fica fora da seleção e da estimativa. Após o tratamento, nenhum campo ficou nulo. Preservamos os 22 alunos com valores extremos plausíveis e as 48 notas iguais a 100, o máximo permitido.

#### O que os 13 testes de qualidade verificam

Cada [teste em SQL](sql/03_qualidade.sql) encontrou zero falhas. Um teste automático usa um arquivo com erros de propósito para garantir que os controles acusam o problema.

1. Nenhum código de aluno se repete.
2. Nenhum código está ausente, vazio ou contém apenas espaços.
3. A nota da prova fica entre 0 e 100.
4. A frequência às aulas fica entre 0% e 100%.
5. As horas de estudo, redes sociais, Netflix e sono são iguais ou superiores a zero.
6. A avaliação de saúde mental fica entre 1 e 10.
7. Gênero, dieta, internet e escolaridade dos pais têm apenas categorias previstas.
8. As bases original, tratada e analítica têm o mesmo número de linhas.
9. Nenhuma das 22 colunas da base analítica tem valores nulos.
10. A idade fica entre 10 e 100 anos.
11. O sono fica entre 0 e 24 h por dia.
12. A frequência de exercício fica entre 0 e 7.
13. Estudo, redes sociais, Netflix e sono somam no máximo 24 h por dia.

#### Para que servem as 6 variáveis derivadas

| [Variável criada em SQL](sql/02_analitico.sql) | Uso |
|---|---|
| `horas_entretenimento` | Somar o tempo diário em redes sociais e Netflix. |
| `faixa_estudo` | Comparar notas por tempo de estudo e definir regras de seleção. |
| `faixa_saude_mental` | Comparar alunos com tempo de estudo parecido e avaliações de saúde mental diferentes. |
| `faixa_entretenimento` | Comparar a distribuição das notas em 3 grupos de tempo de tela. |
| `faixa_sono` | Ver se a relação com a nota muda conforme as horas de sono. |
| `faixa_nota` | Mostrar quantos alunos há em cada intervalo de notas. |

Nas faixas de horas, o limite inferior entra no grupo e o superior entra no seguinte. A nota média foi 65,01 com menos de 5 h de sono, 72,97 de 7 a menos de 8 h e 70,49 com 8 h ou mais.

### Arquitetura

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

O DuckDB monta o banco em memória. O app e o notebook usam as mesmas [métricas](src/metricas.py) e os mesmos [gráficos](src/graficos.py). A base tem uma linha por aluno, sem histórico de provas, então um modelo estrela só obrigaria a juntar tabelas para recuperar informações que já aparecem uma vez por aluno.

### Método estatístico

- **Correlação.** Pearson mede a força de uma relação linear; Spearman confirma pela ordem dos alunos. O estudo teve a maior correlação com a nota pelos dois métodos (0,83 e 0,81).
- **Diferenças entre grupos.** Teste t de Welch para duas médias e ANOVA para três ou mais grupos. O valor-p é a chance de ver uma diferença desse tamanho só por acaso; abaixo de 0,05, tratamos como diferença real. Gênero (p = 0,87), dieta (0,28), internet (0,23), escolaridade dos pais (0,58), trabalho (0,39) e atividade extracurricular (0,98) não mostraram diferença. Saúde mental (p < 0,001) e sono (p = 0,001) mostraram.
- **Incerteza.** A média de quem estuda de 3 a menos de 4 h superou em 9,75 pontos a de quem estuda de 2 a menos de 3 h. Com 10.000 sorteios com reposição (*bootstrap*), o intervalo de confiança de 95% vai de 7,90 a 11,59 pontos.
- **Estimativa de nota.** Regressão linear com seis hábitos: estudo, saúde mental, entretenimento, sono, exercício e presença nas aulas. Em 200 alunos separados para teste, o erro médio foi de 4,12 pontos, contra 12,38 de quem chutasse a média para todos; em 90% dos alunos, o erro ficou abaixo de 8,01 pontos. O modelo explicou 90% da variação das notas (R² de 0,90).
- **Sinais de dados simulados.** A maior correlação entre dois hábitos foi 0,04 (redes sociais e presença), sem contar o entretenimento com suas partes. Antes do limite de 0 a 100, 37 das 1.000 estimativas passaram de 100.

#### Avaliação das três formas de escolher

**Acerto** é a parte da lista que ficou abaixo do corte. **Cobertura** é a parte dos alunos em risco que entrou na lista. O máximo possível é o número de vagas dividido pelo total em risco. Quando há menos vagas que alunos em risco, 100% de acerto significa que todos os chamados estavam em risco. Em todas as formas, o menor código de aluno desempata.

Na turma inteira, cada aluno foi estimado por um modelo que não o viu (validação cruzada em 5 partes). O app usa essas mesmas estimativas.

| Estratégia com 150 vagas | Selecionados | Em risco | Acerto | Cobertura dos 280 | Máximo possível | Vagas livres |
|---|---:|---:|---:|---:|---:|---:|
| Menos de 2 h de estudo | 133 | 125 | 93,98% | 44,64% | 53,57% | 17 |
| Menos horas de estudo primeiro | 150 | 138 | 92% | 49,29% | 53,57% | 0 |
| Menores notas estimadas | 150 | 150 | 100% | 53,57% | 53,57% | 0 |

Em 200 divisões aleatórias da turma (80% para treinar e 20% para testar, com 30 vagas):

| Estratégia | Média de alunos em risco alcançados | Mínimo | Máximo |
|---|---:|---:|---:|
| Menos de 2 h de estudo | 24,5 | 14 | 30 |
| Menos horas de estudo primeiro | 27,0 | 19 | 30 |
| Menores notas estimadas | 29,7 | 27 | 30 |

A nota estimada teve o maior alcance médio nos 9 cenários da [tabela de sensibilidade](https://nbviewer.org/github/MateusPerazzo/analise-habitos-estudantes/blob/main/notebooks/analise.ipynb#Sensibilidade-ao-corte-e-%C3%A0s-vagas). O cenário mais apertado foi o de corte 70 com 10% de vagas: 20,00 contra 19,96 da ordem por horas de estudo.

### Como rodar

Abra o terminal na pasta que contém `rodar_tudo.py`. O [CSV](data/raw/habitos_e_desempenho_estudantil.csv) já acompanha o projeto. Use Python 3.12 e uma conexão à internet para instalar os pacotes.

#### Windows (PowerShell)

Use uma pasta com caminho curto, por exemplo `C:\projetos\klubi`. Se aparecer `WinError 206` durante a instalação, o caminho de algum arquivo ultrapassou o limite do Windows. Copie o projeto sem a pasta `.venv` para um caminho mais curto e repita os passos.

1. `py -3.12 --version` mostra `Python 3.12.x`.
2. `py -3.12 -m venv .venv` cria a pasta `.venv` com o ambiente isolado do projeto.
3. `.\.venv\Scripts\Activate.ps1` ativa o ambiente e o terminal passa a indicar `(.venv)`.
4. `pip install -r requirements.txt` instala os pacotes nas versões indicadas.
5. `python rodar_tudo.py` atualiza o notebook e mostra `13 de 13 OK` e a quantidade de testes automáticos que passaram.
6. `python -m streamlit run app/app.py` mostra o endereço local do app, normalmente `http://localhost:8501`.

#### Mac/Linux

1. `python3.12 --version` mostra `Python 3.12.x`.
2. `python3.12 -m venv .venv` cria a pasta `.venv` com o ambiente isolado do projeto.
3. `source .venv/bin/activate` ativa o ambiente e o terminal passa a indicar `(.venv)`.
4. `pip install -r requirements.txt` instala os pacotes nas versões indicadas.
5. `python rodar_tudo.py` atualiza o notebook e mostra `13 de 13 OK` e a quantidade de testes automáticos que passaram.
6. `python -m streamlit run app/app.py` mostra o endereço local do app, normalmente `http://localhost:8501`.

Abra o endereço indicado para ver as três abas. Para encerrar o app, pressione `Ctrl+C` no terminal.

Com o ambiente ainda ativo, execute `python -m jupyter notebook notebooks/analise.ipynb`. O navegador abre a análise com as tabelas já calculadas. Os gráficos interativos precisam de internet para carregar a biblioteca Plotly.

#### Para quem for rodar com IA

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
Testes de qualidade dos dados: 13 de 13 OK
Testes automáticos: <quantidade de testes aprovados> passed
Notebook executado: notebooks/analise.ipynb
Para abrir o app: python -m streamlit run app/app.py
```

### Fonte dos dados

O arquivo `habitos_e_desempenho_estudantil.csv` vem do [enunciado do desafio de Analytics Engineer da Klubi](https://github.com/somosbro/data-analysis-challenge-klubi).

### Quem participou

- **Mateus (autor):** definiu o problema e a aplicação, tomou as decisões de análise e de tratamento dos dados e revisou cada etapa.
- **Claudete:** assistente de IA do Mateus (agente baseado no Claude, da Anthropic). Ajudou no planejamento, conferiu os números e revisou o resultado.
- **Codex (GPT-6.3-Astra, da OpenAI):** escreveu o código a partir do plano e das decisões do Mateus.
