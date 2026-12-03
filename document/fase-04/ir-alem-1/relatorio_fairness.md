# Relatório técnico — Ética, vieses e fairness no classificador de cardiomegalia

**CardioIA · Fase 4 · Ir Além 1** · Grupo Zion — Cesar Martinho de Azeredo (RM568140), Carlos Alberto Florindo Costato (RM567005), Phellype Matheus Giacoia Flaibam Massarente (RM566826)

> Os valores marcados com **[ ]** são impressos na seção 5 do notebook [`03_fairness_vieses.ipynb`](../../../notebooks/fase-04/ir-alem-1/03_fairness_vieses.ipynb). Preencha-os após a execução.

## 1. Contexto

O modelo da Parte 2 classifica radiografias de tórax PA em *cardiomegalia* ou *sem achados*. Numa triagem, o erro mais grave é o **falso negativo**: o paciente com coração aumentado não é encaminhado. Por isso a pergunta central desta análise é: **o modelo detecta cardiomegalia com a mesma sensibilidade em todos os grupos de pacientes?** Os atributos sensíveis disponíveis no NIH ChestX-ray14 são apenas **sexo** e **idade**, analisada em três faixas (< 40, 40–59 e ≥ 60 anos).

## 2. Limitações do dataset

| Limitação | Evidência | Implicação |
|---|---|---|
| **Desbalanceamento de classes** | Cardiomegalia é ~2,5% do NIH; reduzimos para 1:2 por amostragem e usamos pesos de classe | A precisão real, com prevalência baixa, será menor que a do teste. |
| **Representatividade por idade** | Jovens < 40 anos representam **[ ]%** do treino, com prevalência de **[ ]%**, contra **[ ]%** nos ≥ 60 | Poucos exemplos positivos jovens → recall menor esperado nesse grupo. |
| **Representatividade por sexo** | Masculino **[ ]%** × feminino **[ ]%** do treino | Desbalanceamento moderado; prevalência de cardiomegalia **[ ]%** × **[ ]%**. |
| **Rótulos ruidosos** | Extraídos dos laudos por processamento de linguagem natural, sem releitura das imagens (acurácia estimada pelo NIH acima de 90%) | Parte dos "erros" do modelo pode ser erro do rótulo. |
| **Centro único** | Todas as imagens são do NIH Clinical Center (EUA) | Não há garantia de desempenho em equipamentos e populações brasileiras. |
| **Atributos ausentes** | Não há raça/etnia, peso, IMC ou condição socioeconômica | Vieses nesses eixos não podem ser auditados — limitação declarada. |
| **Qualidade dos metadados** | Idades impossíveis (ex.: 412 anos) | Tratadas como "desconhecida" e excluídas da análise por faixa. |

## 3. Métricas de fairness aplicadas

Usamos o `MetricFrame` do **Fairlearn** no conjunto de teste (pacientes nunca vistos no treino), com o limiar global de **[ ]** escolhido na validação.

| Atributo | Dif. paridade demográfica | Razão paridade demográfica | Dif. igualdade de oportunidade (TPR) | IC 95% (bootstrap) | Dif. *equalized odds* |
|---|---|---|---|---|---|
| Sexo | [ ] | [ ] | [ ] | [ ] | [ ] |
| Faixa etária | [ ] | [ ] | [ ] | [ ] | [ ] |

**Escolha da métrica principal.** A paridade demográfica (mesma taxa de positivos em todos os grupos) não é adequada aqui: a cardiomegalia é de fato mais comum em idosos, então taxas de seleção diferentes são esperadas e corretas. Priorizamos **igualdade de oportunidade** (mesmo recall entre grupos), porque ela mede diretamente o risco de **subdiagnóstico**, e ***equalized odds***, que também considera a taxa de falsos positivos (encaminhamentos desnecessários). Como os grupos de teste são pequenos, reportamos um intervalo de confiança de 95% por *bootstrap* (1.000 reamostragens) para a diferença de recall.

## 4. Resultados

- Recall por sexo: feminino **[ ]**, masculino **[ ]**. Recall por faixa: < 40 **[ ]**, 40–59 **[ ]**, ≥ 60 **[ ]**.
- O grupo mais prejudicado foi **[ ]**, com recall **[ ]** pontos abaixo do melhor grupo.
- O intervalo de confiança da diferença de recall **[inclui / não inclui]** o zero; logo, a disparidade **[não é / é]** estatisticamente clara com o tamanho de amostra disponível.

## 5. Mitigação testada e implicações éticas

**Pós-processamento com limiares por grupo:** na validação, escolhemos para cada grupo o limiar que reproduz o recall global do modelo (igualdade de oportunidade) e aplicamos esses limiares no teste, sem retreinar a CNN.

| Atributo | Cenário | Recall geral | FPR geral | Dif. TPR | Dif. *equalized odds* |
|---|---|---|---|---|---|
| Faixa etária | Antes | [ ] | [ ] | [ ] | [ ] |
| Faixa etária | Depois | [ ] | [ ] | [ ] | [ ] |

**Trade-off:** igualar o recall costuma aumentar a taxa de falsos positivos de algum grupo — mais pacientes encaminhados a um ecocardiograma sem necessidade. Em triagem cardiológica, consideramos esse custo aceitável diante do risco de subdiagnóstico. Por outro lado, usar sexo ou idade explicitamente na decisão é **tratamento diferenciado**: precisa ser transparente, justificado clinicamente e validado por especialistas.

**Outras práticas de mitigação propostas:**

1. **Dados:** reamostrar ou reponderar grupos sub-representados no treino (por exemplo, pesos por faixa etária na perda) e, principalmente, coletar exames de outros hospitais, incluindo hospitais brasileiros.
2. **Avaliação:** relatar sempre as métricas por grupo, não só a média; exigir validação externa antes de qualquer uso clínico.
3. **Monitoramento:** acompanhar recall e FPR por grupo em produção, com alerta quando a diferença passar de um limite definido.
4. **Supervisão humana:** o modelo é **apoio à decisão**; o laudo é sempre do médico (princípio alinhado à LGPD, ao CFM e às diretrizes de IA confiável).
5. **Transparência:** documentar as limitações deste relatório num *model card* que acompanhe o modelo.

## 6. Conclusão

[Resumo em 3–4 linhas: há ou não disparidade relevante, quem é prejudicado, se a mitigação resolveu e a que custo, e o que seria necessário antes de qualquer uso real.]
