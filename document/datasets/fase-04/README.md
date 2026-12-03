# Dados da Fase 4 — NIH ChestX-ray14

Os dados **não são versionados**: o NIH ChestX-ray14 tem ~45 GB e licença própria (CC0, com pedido de citação do NIH).

> ⚠️ A licença acima veio da entrega original e **ainda não foi conferida** na página do Kaggle — ver a ficha de proveniência no fim deste arquivo.

| Arquivo | Onde fica | Como é gerado |
|---|---|---|
| `data.zip` (NIH ChestX-ray14) | `/content/nih/` no Colab | Baixado do [Kaggle](https://www.kaggle.com/datasets/nih-chest-xrays/data) pelo notebook 01 |
| `cardioia_nih_224.npz` | `MyDrive/CardioIA_Fase4/dados_processados/` | Notebook 01 (imagens 224×224 já pré-processadas, por conjunto) |
| `meta_treino.csv`, `meta_validacao.csv`, `meta_teste.csv` | mesma pasta | Notebook 01 (imagem, paciente, idade, sexo, incidência, rótulo) |
| `config_preprocessamento.json` | mesma pasta | Notebook 01 (todos os parâmetros, para reprodutibilidade) |

**Citação do dataset:** Wang X, Peng Y, Lu L, Lu Z, Bagheri M, Summers RM. *ChestX-ray8: Hospital-scale Chest X-ray Database and Benchmarks on Weakly-Supervised Classification and Localization of Common Thorax Diseases.* IEEE CVPR 2017.

## Ficha de proveniência (regra 5 do `AGENTS.md`)

| Campo | Valor |
|---|---|
| Base | NIH ChestX-ray14 — 112.120 radiografias de tórax de 30.805 pacientes |
| Fonte (página) | [kaggle.com/datasets/nih-chest-xrays/data](https://www.kaggle.com/datasets/nih-chest-xrays/data) |
| Citação | Wang X, Peng Y, Lu L, Lu Z, Bagheri M, Summers RM. *ChestX-ray8: Hospital-scale Chest X-ray Database and Benchmarks on Weakly-Supervised Classification and Localization of Common Thorax Diseases.* IEEE CVPR 2017. |
| Licença | > ⚠️ TODO(humano): conferir na página do Kaggle e colar aqui a licença do dataset |
| Data de acesso | > ⚠️ TODO(humano): colar aqui a data de acesso (download feito pelo notebook 01 no Colab) |
| Uso | Acadêmico (FIAP, Fase 4); sem aplicação clínica. Dado público anonimizado — atributos usados: idade, sexo e incidência. |
