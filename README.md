# Hábitos e desempenho de estudantes

Case técnico de Analytics Engineer (estágio) da Klubi. A Klubi entregou uma base com os hábitos e as notas de 1.000 estudantes e pediu para explorar e tratar os dados, descobrir o que mais influencia as notas, propor uma aplicação prática e comunicar as conclusões.

## Conclusões em 1 minuto

**O que os dados mostram**

- **Estudo.** É o hábito mais ligado à nota, com correlação de **0,83** (numa escala de −1 a 1).
- **Saúde mental.** Entre quem estuda de 3 a menos de 4 h por dia, o grupo com saúde mental alta teve média **13,39 pontos** maior que o de saúde mental baixa.
- **Entretenimento.** Quem soma menos de 3 h diárias de redes sociais e Netflix teve média **12,73 pontos** maior que quem soma 6 h ou mais.
- **Grupos.** Gênero, dieta, internet, trabalho e escolaridade dos pais quase não mudam a nota: as médias ficam entre 68 e 71.

Essas associações não provam que os hábitos causaram as diferenças de nota.

**A aplicação que propusemos.** Para mostrar o que dá para fazer com esses dados, criamos um cenário: uma escola com poucas vagas de tutoria que quer agir antes da nota ruim, e não depois. A base funciona como uma turma que já fez a prova. Com ela, o app aprende como os hábitos se ligam à nota. Numa turma nova, a escola coletaria só os hábitos no início do período, e o app apontaria quem tende a ficar abaixo de 60, a tempo de oferecer tutoria.

**Resultado.** Aqui as notas já existem, então serviram só de gabarito: o app estimou a nota de cada aluno sem ver a nota dele. Em 200 testes com alunos que o modelo não conhecia, com 30 vagas, a lista pela nota estimada chamou em média **29,7 alunos que realmente precisavam de apoio**. Chamar quem estuda menos chegou a **27,0**, e a regra de menos de 2 h por dia, a **24,5**. [A base parece simulada](#limitações), então os números exatos devem mudar numa escola real.

[Ver a análise no nbviewer](https://nbviewer.org/github/MateusPerazzo/analise-habitos-estudantes/blob/main/notebooks/analise.ipynb) · [Ver o app em três telas](#aplicação-prática) · [Como rodar](#como-rodar)

## Respostas ao enunciado

| Tarefa ou pergunta | Resposta | Onde conferir |
|---|---|---|
| 1. Exploração | São 1.000 alunos e 16 colunas (um código, 9 numéricas e 6 categorias; o tipo de cada uma está no [dicionário de dados](docs/dicionario-de-dados.md)). A nota média foi 69,6 e 280 ficaram abaixo de 60. Há 91 registros ambíguos de escolaridade dos pais. Os 13 testes de qualidade passaram. | [Os dados e como tratamos](#os-dados-e-como-tratamos), [1. Diagnóstico da base](https://nbviewer.org/github/MateusPerazzo/analise-habitos-estudantes/blob/main/notebooks/analise.ipynb#1.-Diagn%C3%B3stico-da-base) e [testes em SQL](sql/03_qualidade.sql) |
| 2. Engenharia de dados | Preservamos os 91 registros com `None` em uma categoria própria. Criamos 6 variáveis para medir o entretenimento e comparar grupos. | [Para que servem as variáveis](#para-que-servem-as-6-variáveis-derivadas), [tratamento](sql/01_staging.sql) e [variáveis derivadas](sql/02_analitico.sql) |
| 3. Análise estatística | Pelo método de Pearson, o estudo teve a maior correlação positiva com a nota (0,83) e o entretenimento, a maior negativa (−0,24). Redes sociais e Netflix tiveram −0,17 cada. | [2. Correlações com a nota](https://nbviewer.org/github/MateusPerazzo/analise-habitos-estudantes/blob/main/notebooks/analise.ipynb#2.-Qual-h%C3%A1bito-tem-a-rela%C3%A7%C3%A3o-mais-forte-com-a-nota?) |
| 4. Aplicação prática | Criamos um cenário de uso: um app para a coordenação de uma escola ou faculdade decidir quem chamar primeiro para a tutoria quando as vagas são limitadas, a partir dos hábitos e antes da prova. Com 150 vagas, a regra de 2 h alcançou 125 dos 280 alunos em risco, a ordem por estudo alcançou 138 e a nota estimada alcançou 150. | [Aplicação prática](#aplicação-prática) |
| 5. Visualização | O app é o painel interativo (dashboard) para explorar as notas e simular escolhas. O notebook traz o mapa de correlações, o gráfico de estudo e nota e a comparação de 3 faixas de entretenimento. | [App](#aplicação-prática), [2. Mapa e dispersão](https://nbviewer.org/github/MateusPerazzo/analise-habitos-estudantes/blob/main/notebooks/analise.ipynb#2.-Qual-h%C3%A1bito-tem-a-rela%C3%A7%C3%A3o-mais-forte-com-a-nota?) e [4. Gráfico de caixas](https://nbviewer.org/github/MateusPerazzo/analise-habitos-estudantes/blob/main/notebooks/analise.ipynb#4.-Como-as-notas-variam-com-o-entretenimento?) |
| Quais hábitos mais afetam as notas? | Estudo (0,83) e saúde mental (0,32) têm as maiores associações positivas. O entretenimento apresenta a maior associação negativa (−0,24). | [9. Conclusões e recomendações](https://nbviewer.org/github/MateusPerazzo/analise-habitos-estudantes/blob/main/notebooks/analise.ipynb#9.-Conclus%C3%B5es-e-recomenda%C3%A7%C3%B5es) |
| Que recomendações práticas surgem dos dados? | Priorize as menores notas estimadas ou, para usar só o tempo de estudo, chame quem estuda menos, com ou sem o limite de 2 h. Na tutoria, converse sobre bem-estar (13,39 pontos de diferença por saúde mental na mesma faixa de estudo) e sobre como dividir o tempo entre estudo e lazer (12,73 pontos entre as faixas extremas de entretenimento). | [5. Escolha dos alunos](https://nbviewer.org/github/MateusPerazzo/analise-habitos-estudantes/blob/main/notebooks/analise.ipynb#5.-Quem-atender-com-150-vagas?) e [9. Recomendações](https://nbviewer.org/github/MateusPerazzo/analise-habitos-estudantes/blob/main/notebooks/analise.ipynb#9.-Conclus%C3%B5es-e-recomenda%C3%A7%C3%B5es) |
| Há diferenças entre grupos (ex.: gênero, saúde mental, etc.)? | Por gênero, as médias variam de 69,37 a 70,65, sem evidência de diferença (p = 0,87). Em saúde mental, a média do grupo com avaliação alta supera a do grupo com avaliação baixa em 12,98 pontos (p < 0,001). | [6. Diferenças entre grupos](https://nbviewer.org/github/MateusPerazzo/analise-habitos-estudantes/blob/main/notebooks/analise.ipynb#6.-H%C3%A1-diferen%C3%A7as-entre-grupos?) e [3. Saúde mental](https://nbviewer.org/github/MateusPerazzo/analise-habitos-estudantes/blob/main/notebooks/analise.ipynb#3.-A-diferen%C3%A7a-por-sa%C3%BAde-mental-aparece-na-mesma-faixa-de-estudo?) |

## Como pensamos

- **Tutoria antes da prova.** O valor está em prever: quando a nota sai, já é tarde para a tutoria evitar o resultado ruim. Por isso a escolha usa só os hábitos, que a escola pode coletar no início do período, e a nota real desta base serve apenas de gabarito para medir o acerto.
- **Risco.** Usamos o corte de 60 pontos como ponto de partida. A [tabela de sensibilidade](https://nbviewer.org/github/MateusPerazzo/analise-habitos-estudantes/blob/main/notebooks/analise.ipynb#Sensibilidade-ao-corte-e-%C3%A0s-vagas) também mostra os resultados com cortes de 50 e 70.
- **Vagas.** O ponto de partida foi 150 vagas (15% da turma). Na [mesma tabela](https://nbviewer.org/github/MateusPerazzo/analise-habitos-estudantes/blob/main/notebooks/analise.ipynb#Sensibilidade-ao-corte-e-%C3%A0s-vagas), comparamos vagas para 10%, 15% e 20% dos alunos de teste.
- **Três formas de escolha.** A regra de 2 h é fácil de explicar e a ordem por horas de estudo permite medir quanto a previsão acrescenta quando as duas listas preenchem todas as vagas.
- **Dados.** Organizamos o tratamento em camadas no SQL (preparação, análise e qualidade), para que qualquer pessoa refaça o caminho a partir do arquivo original.

A coordenação pode ajustar o corte e o número de vagas no app.

## Mapa do repositório

Depois das [respostas](#respostas-ao-enunciado), confira os cálculos no [notebook](https://nbviewer.org/github/MateusPerazzo/analise-habitos-estudantes/blob/main/notebooks/analise.ipynb) e experimente as três formas de escolher alunos no [app](#aplicação-prática).

- [data/raw/](data/raw/) contém o CSV original.
- [sql/](sql/) prepara os dados, cria as variáveis e verifica a qualidade.
- [src/](src/) reúne os cálculos e gráficos usados pelo notebook e pelo app.
- [notebooks/](https://nbviewer.org/github/MateusPerazzo/analise-habitos-estudantes/blob/main/notebooks/analise.ipynb) apresenta a análise com tabelas e gráficos interativos.
- [app/](app/) contém o simulador de tutoria e a estimativa de nota.
- [.streamlit/](.streamlit/) configura a aparência e o funcionamento do app.
- [tests/](tests/) verifica os dados, os cálculos e as telas.
- [docs/](docs/) contém as [decisões e seus motivos](docs/DECISOES.md) e o [dicionário de dados](docs/dicionario-de-dados.md).
- [docs/imagens/](docs/imagens/) guarda as capturas das telas e dos gráficos.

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

Esta é a aplicação que criamos em cima da base. A coordenação de uma escola ou faculdade usa o app para decidir quem chamar primeiro para a tutoria. Na aba **Priorizar apoio**, ela informa quantas vagas tem e qual nota considera risco, e o app monta a lista. O uso previsto é com uma turma nova, que ainda não fez a prova; nesta base, a nota real serve só de gabarito.

O app oferece três formas de montar a lista, para a coordenação comparar:

- **Ordem pela nota estimada.** Começa por quem tem a menor nota prevista pelos hábitos.
- **Menos horas de estudo primeiro.** Usa só as horas de estudo, até preencher as vagas.
- **Regra simples.** Chama quem estuda menos de 2 h por dia, até o limite de vagas.

Para comparar as três de forma justa, repetimos o teste 200 vezes, sempre com alunos que o modelo não tinha visto e com as mesmas 30 vagas:

| Forma de escolher | Alunos em risco entre os 30 chamados (média) | Pior caso | Melhor caso |
|---|---:|---:|---:|
| Ordem pela nota estimada | 29,7 | 27 | 30 |
| Menos horas de estudo primeiro | 27,0 | 19 | 30 |
| Regra simples (menos de 2 h) | 24,5 | 14 | 30 |

A ordem pela nota estimada ficou na frente também com outros cortes de nota (50, 60 e 70) e outras quantidades de vagas. As tabelas completas, com acerto e cobertura, estão na [seção 5 do notebook](https://nbviewer.org/github/MateusPerazzo/analise-habitos-estudantes/blob/main/notebooks/analise.ipynb#5.-Quem-atender-com-150-vagas?).

A coordenação pode baixar a lista em CSV, que abre direto no Excel. A lista não mostra gênero nem escolaridade dos pais, para que a escolha não dependa disso. Ela indica quem precisa de atenção, mas não o motivo: por isso, a recomendação é sempre conversar com o aluno.

### Visão geral

![Distribuição das notas e relação entre hábitos e desempenho](docs/imagens/visao-geral.png)

### Priorizar apoio

![Simulação da escolha de alunos para as vagas de tutoria](docs/imagens/priorizar-apoio.png)

### Estimar nota

![Estimativa de nota a partir dos hábitos de um aluno](docs/imagens/estimar-nota.png)

### Como aplicar a ideia na Klubi

A lógica do case vale para um consórcio: usar o comportamento de hoje para agir antes do problema. Na escola, o problema é a nota baixa. Na Klubi, seria o atraso da parcela.

- **Prever.** Com o histórico de cada cliente, como pagamentos anteriores e uso do app, um modelo estimaria quem tende a atrasar a próxima parcela, ainda antes do vencimento.
- **Agir.** O agente automatizado de atendimento procuraria esses clientes primeiro, antes do vencimento, com um lembrete, a segunda via do boleto ou uma opção de negociação. Os casos que precisassem de uma pessoa iriam para a equipe humana, começando pelos de maior risco, do mesmo jeito que as vagas de tutoria vão primeiro para quem mais precisa.
- **Medir.** A Klubi compararia a lista do modelo com uma regra simples, como "quem já atrasou antes", e veria em qual delas apareceram mais clientes que de fato atrasaram.

Mesmo com o atendimento automatizado, a ordem importa: mensagens demais incomodam quem paga em dia, e o tempo da equipe humana continua limitado.

## Os dados e como tratamos

Cada linha representa um aluno. Das 16 colunas originais, uma identifica o aluno, 9 são numéricas e 6 representam categorias. As notas vão de 18,4 a 100, com média de 69,6. A faixa mais comum, de 70 a menos de 80 pontos, reúne 234 alunos.

O valor `None` aparece 91 vezes na escolaridade dos pais. Pode significar "nenhuma escolaridade" ou "não informado". Mantivemos esses casos numa categoria separada para não presumir nenhum dos dois sentidos. "Não informado" é apenas o rótulo usado na tabela. A escolaridade dos pais fica fora da seleção e da estimativa.

Após o tratamento, nenhum campo ficou nulo. Preservamos os 22 alunos com valores extremos plausíveis e as 48 notas iguais a 100, o máximo permitido.

### O que os 13 testes de qualidade verificam

Cada [teste em SQL](sql/03_qualidade.sql) encontrou zero falhas. Um valor nulo também reprova a verificação da faixa correspondente.

1. Nenhum código de aluno se repete.
2. Nenhum código está ausente, vazio ou contém apenas espaços.
3. A nota da prova fica entre 0 e 100.
4. A frequência às aulas fica entre 0% e 100%.
5. As horas de estudo, redes sociais, Netflix e sono são iguais ou superiores a zero.
6. A avaliação de saúde mental fica entre 1 e 10.
7. Gênero, dieta, internet e escolaridade dos pais têm apenas categorias previstas.
8. As bases original, tratada e analítica têm o mesmo número de linhas.
9. Nenhuma das 22 colunas da base analítica tem valores nulos, inclusive respostas de sim ou não e faixas.
10. A idade fica entre 10 e 100 anos.
11. O sono fica entre 0 e 24 h por dia.
12. A frequência de exercício fica entre 0 e 7.
13. Estudo, redes sociais, Netflix e sono somam no máximo 24 h por dia.

### Para que servem as 6 variáveis derivadas

| [Variável criada em SQL](sql/02_analitico.sql) | Uso |
|---|---|
| `horas_entretenimento` | Somar o tempo diário em redes sociais e Netflix. |
| `faixa_estudo` | Comparar notas por tempo de estudo e definir regras de seleção. |
| `faixa_saude_mental` | Comparar alunos com tempo de estudo parecido e avaliações de saúde mental diferentes. |
| `faixa_entretenimento` | Comparar a distribuição das notas em 3 grupos de tempo de tela. |
| `faixa_sono` | Ver se a relação com a nota muda conforme as horas de sono. |
| `faixa_nota` | Mostrar quantos alunos há em cada intervalo de notas. |

Nas faixas de horas, o limite inferior entra no grupo e o superior entra no seguinte. A nota média foi 65,01 com menos de 5 h de sono, 72,97 de 7 a menos de 8 h e 70,49 com 8 h ou mais.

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

## Método estatístico

Pearson mede a intensidade e a direção de uma relação linear. Spearman compara a posição dos alunos quando ordenados por cada variável. O estudo também teve a maior correlação com a nota por esse método (0,81).

Para comparar duas médias, usamos o teste t de Welch. Para três ou mais grupos, usamos a análise de variância de um fator (ANOVA). Se as médias reais fossem iguais, o valor-p seria a probabilidade de observar por acaso uma diferença desse tamanho ou maior. Consideramos p abaixo de 0,05 como evidência de diferença em cada comparação exploratória.

A média de quem estuda de 3 a menos de 4 h superou em **9,75 pontos** a de quem estuda de 2 a menos de 3 h. Para estimar a incerteza, repetimos 10.000 sorteios dentro de cada grupo, permitindo que o mesmo aluno aparecesse mais de uma vez por sorteio. Esse método, chamado *bootstrap*, produziu um intervalo de confiança de 95% de **7,90 a 11,59 pontos** para a diferença.

A aba **Estimar nota** usa regressão linear, um modelo que combina seis medidas com pesos ajustados nos 800 alunos de treino. Entram no cálculo estudo, saúde mental, entretenimento, sono, exercício e presença nas aulas.

Nos 200 alunos de teste, a distância média entre a previsão e a nota real foi de **4,12 pontos**. Prever a média do treino para todos resultou em erro médio de **12,38 pontos**. Em 90% dos alunos de teste, o erro ficou abaixo de 8,01 pontos. O app limita os controles aos valores observados e avisa se a estimativa sair da escala. Calculamos os erros antes de limitar a estimativa individual do app à escala de 0 a 100.

## Como rodar

Abra o terminal na pasta que contém `rodar_tudo.py`. O [CSV](data/raw/habitos_e_desempenho_estudantil.csv) já acompanha o projeto. Use Python 3.12 e uma conexão à internet para instalar os pacotes.

### Windows (PowerShell)

Use uma pasta com caminho curto, por exemplo `C:\projetos\klubi`. Se aparecer `WinError 206` durante a instalação, o caminho de algum arquivo ultrapassou o limite do Windows. Copie o projeto sem a pasta `.venv` para um caminho mais curto e repita os passos.

1. `py -3.12 --version` mostra `Python 3.12.x`.
2. `py -3.12 -m venv .venv` cria a pasta `.venv` com o ambiente isolado do projeto.
3. `.\.venv\Scripts\Activate.ps1` ativa o ambiente e o terminal passa a indicar `(.venv)`.
4. `pip install -r requirements.txt` instala os pacotes nas versões indicadas.
5. `python rodar_tudo.py` atualiza o notebook e mostra `13 de 13 OK` e a quantidade de testes automáticos que passaram.
6. `python -m streamlit run app/app.py` mostra o endereço local do app, normalmente `http://localhost:8501`.

### Mac/Linux

1. `python3.12 --version` mostra `Python 3.12.x`.
2. `python3.12 -m venv .venv` cria a pasta `.venv` com o ambiente isolado do projeto.
3. `source .venv/bin/activate` ativa o ambiente e o terminal passa a indicar `(.venv)`.
4. `pip install -r requirements.txt` instala os pacotes nas versões indicadas.
5. `python rodar_tudo.py` atualiza o notebook e mostra `13 de 13 OK` e a quantidade de testes automáticos que passaram.
6. `python -m streamlit run app/app.py` mostra o endereço local do app, normalmente `http://localhost:8501`.

Abra o endereço indicado para ver as três abas. Para encerrar o app, pressione `Ctrl+C` no terminal.

Com o ambiente ainda ativo, execute `python -m jupyter notebook notebooks/analise.ipynb`. O navegador abre a análise com as tabelas já calculadas. Os gráficos interativos precisam de internet para carregar a biblioteca Plotly.

## Para quem for rodar com IA

**Para entender o projeto**, leia nesta ordem:
1. as seções "Conclusões em 1 minuto" e "Respostas ao enunciado", no começo deste README;
2. o notebook `notebooks/analise.ipynb`, que mostra cada número com o código que o gera;
3. `sql/` (preparação, análise e qualidade dos dados) e `src/metricas.py` (cálculos e modelo);
4. `app/app.py` (o app) e `tests/` (o que cada parte deve garantir).

**Para rodar**, execute apenas o início correspondente ao sistema e continue na parte comum. Pare se algum comando falhar.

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

Para subir o app e o notebook sem janela (útil numa execução automática), rode cada comando em segundo plano. Os dois ficam ativos até serem encerrados:

```text
python -m streamlit run app/app.py --server.headless true --server.port 8501
python -m jupyter notebook notebooks/analise.ipynb --no-browser --port 8888
```

O app está no ar quando `http://localhost:8501/_stcore/health` responde `ok`.

Observações:
- Se o PowerShell bloquear o `Activate.ps1`, rode `Set-ExecutionPolicy -Scope Process Bypass` antes, ou use `.\.venv\Scripts\python.exe` no lugar de `python`.
- O `rodar_tudo.py` executa o notebook e grava o resultado nele. Por isso o Git mostra `notebooks/analise.ipynb` como modificado. Só mudam horários e códigos internos dos gráficos; os números são os mesmos.
- Avisos do Jupyter no terminal, como `RuntimeWarning` ou "Kernel is running over TCP without encryption", são normais e não indicam erro.

## Limitações

- **Os dados parecem simulados.** Os hábitos quase não se relacionam entre si, mas juntos explicam cerca de 90% das notas, o que é raro em dados reais. E 48 alunos tiraram exatamente 100. A análise mostra o método; numa escola real, os números exatos devem mudar.
- **Relação não é causa.** A base mostra o que acontece junto, não o que provoca o quê.
- **A coleta antes da prova é uma suposição.** O arquivo não registra quando os hábitos foram coletados.
- **A nota máxima é 100.** Esse teto pode esconder diferenças entre os melhores alunos.
- **Ainda não sabemos se a tutoria melhora a nota.** Para isso, seria preciso acompanhar os alunos depois.

Os números por trás desses sinais estão no [notebook](https://nbviewer.org/github/MateusPerazzo/analise-habitos-estudantes/blob/main/notebooks/analise.ipynb#9.-Conclus%C3%B5es-e-recomenda%C3%A7%C3%B5es).

## Próximos passos

Validar o corte de 60 e comparar as três estratégias em uma nova turma antes de oferecer as vagas. Revisar os casos que ficaram de fora e acompanhar as notas após a tutoria.

## Fonte dos dados

O arquivo `habitos_e_desempenho_estudantil.csv` vem do [enunciado do desafio de Analytics Engineer da Klubi](https://github.com/somosbro/data-analysis-challenge-klubi).

## Quem participou

- **Mateus (autor):** definiu o problema e a aplicação, tomou as decisões de análise e de tratamento dos dados e revisou cada etapa.
- **Claudete:** assistente de IA do Mateus (agente baseado no Claude, da Anthropic). Ajudou no planejamento, conferiu os números e revisou o resultado.
- **Codex (GPT-6.3-Astra, da OpenAI):** escreveu o código a partir do plano e das decisões do Mateus.
