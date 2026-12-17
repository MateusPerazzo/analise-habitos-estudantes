# Decisões do case

As principais escolhas do projeto e o motivo de cada uma, agrupadas por tema.

## Dados

1. **CSV original intacto.** O arquivo fica em `data/raw/` e nunca é alterado. Todo tratamento acontece em SQL, para que qualquer pessoa refaça o caminho a partir da fonte.
2. **SQL com DuckDB em três camadas.** A preparação (*staging*) converte tipos e traduz categorias. A camada analítica cria as variáveis derivadas. A camada de qualidade reúne testes que precisam dar zero. O DuckDB lê o CSV direto e roda em memória, sem servidor.
3. **Sem modelo estrela.** A base tem uma linha por aluno, sem histórico de provas. Separar fatos e dimensões só obrigaria a juntar tabelas para recuperar informações que já aparecem uma vez por aluno.
4. **Colunas em português.** Os nomes são traduzidos na preparação, conforme o [dicionário de dados](dicionario-de-dados.md).
5. **`None` na escolaridade dos pais.** O valor é ambíguo: pode ser "nenhuma escolaridade" ou "não informado". Os 91 casos ficam numa categoria própria, para não presumir nenhum dos dois sentidos. A variável não entra na seleção nem na estimativa.
6. **Valores extremos e notas 100 preservados.** Os 22 alunos com valores extremos têm números plausíveis. As 48 notas 100 são o máximo permitido, não erro.
7. **13 testes de qualidade.** Cobrem códigos únicos e preenchidos, nulos em colunas obrigatórias, limites de nota, frequência, saúde mental, idade, sono e exercício, categorias previstas, soma de horas por dia e o mesmo número de linhas em todas as camadas. Um teste automático usa um CSV fictício com erros de propósito para garantir que os controles acusam o problema.
8. **Variáveis derivadas com uso definido.** O tempo de entretenimento soma redes sociais e Netflix. As faixas de estudo, saúde mental, entretenimento, sono e nota servem às comparações por grupo. Nas faixas de horas, o limite inferior entra no grupo e o superior entra no seguinte.

## Análise

9. **Notebook com perguntas.** Cada seção responde a uma pergunta, na ordem das tarefas do enunciado. As três perguntas da síntese aparecem como subtítulos das conclusões.
10. **Associação, não causa.** A base é observacional. Os textos falam em associação e não afirmam que um hábito causou a diferença de nota.
11. **Pearson e Spearman.** Pearson mede a relação linear; Spearman confirma a ordem quando a relação não é linear.
12. **Saúde mental na mesma faixa de estudo.** Comparar alunos que estudam o mesmo tanto mostra que a diferença por saúde mental não vem do tempo de estudo.
13. **Testes de significância nas diferenças entre grupos.** Teste t de Welch para duas médias e ANOVA para três ou mais grupos, com limite de 0,05. São testes exploratórios, sem ajuste para comparações múltiplas.
14. **Incerteza por *bootstrap*.** O intervalo de confiança da diferença entre faixas de estudo vem de 10.000 sorteios com reposição.
15. **Dados pessoais fora das decisões.** Gênero, escolaridade dos pais e outras características servem só para descrever a amostra. Usá-los para escolher quem recebe apoio seria discriminatório, e eles quase não mudam a nota.

## Aplicação

16. **Priorizar vagas de tutoria.** A coordenação tem menos vagas do que alunos em risco e precisa decidir quem chamar primeiro. É uma decisão concreta, que usa a análise e pode ser medida.
17. **Cenário antes da prova.** Os hábitos são coletados no início do período para estimar quem tende a ficar abaixo de 60 na próxima prova. A nota real serve só para avaliar a escolha. Se a nota já for conhecida, basta ordenar por ela.
18. **Pontos de partida: corte de 60 e 150 vagas (15% da turma).** Com menos vagas do que alunos em risco, a ordem de escolha importa. Uma tabela de sensibilidade testa cortes de 50, 60 e 70 e vagas de 10%, 15% e 20%.
19. **Três estratégias com o mesmo limite de vagas.** A regra de menos de 2 h de estudo é fácil de explicar. A ordem por menos horas de estudo preenche todas as vagas com um critério simples. A ordem pela nota estimada usa os seis hábitos. Comparar as três mostra quanto a estimativa acrescenta sobre uma regra simples.
20. **Avaliação fora do treino.** O app usa estimativas por validação cruzada em 5 partes, então nenhum aluno é avaliado por um modelo que o viu. A comparação entre estratégias repete 200 divisões entre treino e teste e mostra a média, o pior e o melhor caso. A cobertura aparece ao lado do máximo possível com as vagas escolhidas.
21. **Estimativa de nota só com hábitos.** Estudo, saúde mental, entretenimento, sono, exercício e frequência às aulas, numa regressão linear. Os controles do app ficam dentro da faixa observada, e a tela mostra o erro em 90% dos alunos de teste.
22. **Lista para a coordenação.** A lista pode ser baixada em CSV e não mostra a nota da prova, o gênero nem a escolaridade dos pais. Ela indica risco; o motivo se descobre conversando com o aluno.

## Apresentação e entrega

23. **Português** no README, nos gráficos, no app e no código.
24. **Streamlit e Plotly.** O app funciona como o painel interativo que o enunciado cita como diferencial. Os gráficos usam uma paleta com contraste conferido e cores distintas para associações positivas e negativas.
25. **README que começa pela resposta.** Resumo, mapa do repositório, como pensamos e uma tabela com a resposta a cada pergunta do enunciado e o link de onde conferir.
26. **Reprodutível por qualquer pessoa ou IA.** Versões travadas no `requirements.txt`, dados no repositório, notebook salvo já executado e um comando único (`rodar_tudo.py`) que confere os dados, roda os testes e atualiza o notebook. O passo a passo foi testado numa cópia nova do projeto.
