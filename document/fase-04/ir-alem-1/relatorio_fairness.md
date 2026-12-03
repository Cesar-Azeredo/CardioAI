# Relatório técnico — Ética, vieses e fairness no classificador de cardiomegalia

**CardioIA · Fase 4 · Ir Além 1** · Grupo Zion — Cesar Martinho de Azeredo (RM568140), Carlos Alberto Florindo Costato (RM567005), Phellype Matheus Giacoia Flaibam Massarente (RM566826)

> Os valores abaixo foram impressos pelo notebook [`03_fairness_vieses.ipynb`](../../../notebooks/fase-04/ir-alem-1/03_fairness_vieses.ipynb), executado em 03/12/2026 sobre as predições de teste da CNN do zero (modelo exportado na Parte 2).

## 1. Contexto

O modelo da Parte 2 classifica radiografias de tórax PA em *cardiomegalia* ou *sem achados*. Numa triagem, o erro mais grave é o **falso negativo**: o paciente com coração aumentado não é encaminhado. Por isso a pergunta central desta análise é: **o modelo detecta cardiomegalia com a mesma sensibilidade em todos os grupos de pacientes?** Os atributos sensíveis disponíveis no NIH ChestX-ray14 são apenas **sexo** e **idade**, analisada em três faixas (< 40, 40–59 e ≥ 60 anos).

## 2. Limitações do dataset

| Limitação | Evidência | Implicação |
|---|---|---|
| **Desbalanceamento de classes** | Cardiomegalia é ~2,5% do NIH; reduzimos para 1:2 por amostragem e usamos pesos de classe | A precisão real, com prevalência baixa, será menor que a do teste. |
| **Representatividade por idade** | Jovens < 40 anos representam **32,6%** do treino, com prevalência de **29,2%**, contra **44,9%** nos ≥ 60 (22,4% do treino) | Esperávamos recall menor nos jovens, mas o pior grupo foi o ≥ 60 (seção 4). |
| **Representatividade por sexo** | Masculino **49,7%** × feminino **50,3%** do treino | Grupos equilibrados em volume; prevalência de cardiomegalia **26,6%** (M) × **39,9%** (F). |
| **Rótulos ruidosos** | Extraídos dos laudos por processamento de linguagem natural, sem releitura das imagens (acurácia estimada pelo NIH acima de 90%) | Parte dos "erros" do modelo pode ser erro do rótulo. |
| **Centro único** | Todas as imagens são do NIH Clinical Center (EUA) | Não há garantia de desempenho em equipamentos e populações brasileiras. |
| **Atributos ausentes** | Não há raça/etnia, peso, IMC ou condição socioeconômica | Vieses nesses eixos não podem ser auditados — limitação declarada. |
| **Qualidade dos metadados** | A versão original dos metadados tinha idades impossíveis (ex.: 412 anos) | Usamos a revisão `Data_Entry_2017_v2020.csv`, sem idades acima de 100; o notebook ainda trataria esses casos como "desconhecida". |

## 3. Métricas de fairness aplicadas

Usamos o `MetricFrame` do **Fairlearn** no conjunto de teste (pacientes nunca vistos no treino), com o limiar global de **0,157** escolhido na validação (maior F1).

| Atributo | Dif. paridade demográfica | Razão paridade demográfica | Dif. igualdade de oportunidade (TPR) | Par comparado | IC 95% da dif. TPR (bootstrap) | Dif. *equalized odds* |
|---|---|---|---|---|---|---|
| Sexo | 0,119 | 0,752 | 0,054 | F − M | [−0,009; 0,117] (inclui 0) | 0,069 |
| Faixa etária | 0,052 | 0,884 | 0,096 | 40–59 − ≥ 60 | [0,000; 0,191] (no limite) | 0,096 |

**Escolha da métrica principal.** A paridade demográfica (mesma taxa de positivos em todos os grupos) não é adequada aqui: a cardiomegalia é de fato mais comum em idosos, então taxas de seleção diferentes são esperadas e corretas. Priorizamos **igualdade de oportunidade** (mesmo recall entre grupos), porque ela mede diretamente o risco de **subdiagnóstico**, e ***equalized odds***, que também considera a taxa de falsos positivos (encaminhamentos desnecessários). Como os grupos de teste são pequenos, reportamos um intervalo de confiança de 95% por *bootstrap* (1.000 reamostragens) para a diferença de recall **com sinal** entre o grupo de maior e o de menor recall. A diferença sem sinal (maior − menor) é sempre ≥ 0 e daria intervalos que quase nunca incluem o zero. Como o par foi escolhido olhando o próprio teste, o intervalo ainda é um pouco otimista.

## 4. Resultados

- Recall por sexo: feminino **0,899**, masculino **0,845**. Recall por faixa: < 40 **0,876**, 40–59 **0,903**, ≥ 60 **0,807**.
- O grupo mais prejudicado foi **≥ 60 anos**, com recall **9,6** pontos abaixo do melhor grupo (40–59). Ele também tem a menor precisão (0,634) e a menor AUC (0,857, contra 0,915 e 0,925 nos outros grupos), mesmo sendo o grupo com maior prevalência no treino.
- Por **sexo**, o intervalo de confiança da diferença de recall **inclui** o zero; logo, a disparidade **não é** estatisticamente clara. As mulheres têm FPR maior (0,229 contra 0,161), o que explica boa parte da diferença de paridade demográfica.
- Por **idade**, o intervalo começa em 0,000: a disparidade contra o grupo ≥ 60 está **no limite** da significância. Tratamos como um sinal de alerta real, mas que precisa de mais dados para ser confirmado.

## 5. Mitigação testada e implicações éticas

**Pós-processamento com limiares por grupo:** na validação, escolhemos para cada grupo o limiar que reproduz o recall global do modelo (igualdade de oportunidade) e aplicamos esses limiares no teste, sem retreinar a CNN.

| Atributo | Cenário | Recall geral | FPR geral | Dif. TPR | Dif. *equalized odds* |
|---|---|---|---|---|---|
| Sexo | Antes | 0,874 | 0,191 | 0,054 | 0,069 |
| Sexo | Depois | 0,876 | 0,197 | 0,030 | 0,044 |
| Faixa etária | Antes | 0,874 | 0,191 | 0,096 | 0,096 |
| Faixa etária | Depois | 0,869 | 0,207 | 0,053 | 0,095 |

Limiares por grupo: sexo F 0,167 e M 0,136; idade < 40 0,135, 40–59 0,185 e ≥ 60 0,101. Por idade, o recall do grupo ≥ 60 subiu de 0,807 para 0,830, mas o do grupo 40–59 caiu de 0,903 para 0,876: a diferença diminuiu em parte porque o melhor grupo piorou. A diferença de *equalized odds* por idade quase não mudou, porque o FPR passou a variar mais entre as faixas.

**Trade-off:** igualar o recall costuma aumentar a taxa de falsos positivos de algum grupo — mais pacientes encaminhados a um ecocardiograma sem necessidade. Em triagem cardiológica, consideramos esse custo aceitável diante do risco de subdiagnóstico. Por outro lado, usar sexo ou idade explicitamente na decisão é **tratamento diferenciado**: precisa ser transparente, justificado clinicamente e validado por especialistas.

**Outras práticas de mitigação propostas:**

1. **Dados:** reamostrar ou reponderar grupos sub-representados no treino (por exemplo, pesos por faixa etária na perda) e, principalmente, coletar exames de outros hospitais, incluindo hospitais brasileiros.
2. **Avaliação:** relatar sempre as métricas por grupo, não só a média; exigir validação externa antes de qualquer uso clínico.
3. **Monitoramento:** acompanhar recall e FPR por grupo em produção, com alerta quando a diferença passar de um limite definido.
4. **Supervisão humana:** o modelo é **apoio à decisão**; o laudo é sempre do médico (princípio alinhado à LGPD, ao CFM e às diretrizes de IA confiável).
5. **Transparência:** documentar as limitações deste relatório num *model card* que acompanhe o modelo.

## 6. Conclusão

Não encontramos disparidade estatisticamente clara por sexo. Por idade, os pacientes com 60 anos ou mais são os mais prejudicados (recall 0,807 contra 0,903), com significância no limite. Os limiares por grupo reduziram a diferença de recall pela metade, ao custo de mais falsos positivos e de um recall menor no grupo 40–59, sem resolver o *equalized odds* por idade. Antes de qualquer uso real, o modelo precisaria de validação externa com dados brasileiros, mais exames de idosos e monitoramento contínuo das métricas por grupo, sempre com o médico como decisor final.
