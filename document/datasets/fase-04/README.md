# Dados da Fase 4 — NIH ChestX-ray14

Os dados **não são versionados**: o NIH ChestX-ray14 tem ~45 GB e licença **CC0: Public Domain** (conferida na página do Kaggle em 03/12/2026), com pedido de citação do NIH.

O notebook 01 aceita duas fontes (variável `FONTE_DADOS`):

- **`huggingface` (padrão, usada na execução versionada):** espelho público com os 12 zips originais do NIH. O notebook lê só o índice de cada zip e baixa por HTTP *Range* apenas as imagens selecionadas (~1,9 GB em vez de ~45 GB), sem login. Cada imagem é conferida pelo CRC32 gravado no zip.
- **`kaggle`:** baixa o zip completo de ~45 GB com as credenciais do Kaggle (Secrets do Colab).

| Arquivo | Onde fica | Como é gerado |
|---|---|---|
| `Data_Entry_2017_v2020.csv`, `train_val_list.txt`, `test_list.txt` | `<pasta do projeto>/nih/` | Baixados do espelho no Hugging Face pelo notebook 01 |
| Imagens selecionadas (PNG 1024×1024) | `<pasta do projeto>/nih/imagens/` (cache) | Notebook 01, por HTTP *Range* nos zips do espelho |
| `data.zip` (só na fonte `kaggle`) | `/content/nih/` no Colab | Baixado do [Kaggle](https://www.kaggle.com/datasets/nih-chest-xrays/data) pelo notebook 01 |
| `cardioia_nih_224.npz` | `<pasta do projeto>/dados_processados/` | Notebook 01 (imagens 224×224 já pré-processadas, por conjunto) |
| `meta_treino.csv`, `meta_validacao.csv`, `meta_teste.csv` | mesma pasta | Notebook 01 (imagem, paciente, idade, sexo, incidência, rótulo) |
| `config_preprocessamento.json` | mesma pasta | Notebook 01 (todos os parâmetros, para reprodutibilidade) |

A pasta do projeto é `MyDrive/CardioIA_Fase4/` no Colab; na execução local, é a pasta indicada pela variável de ambiente `CARDIOIA_PASTA`.

**Citação do dataset:** Wang X, Peng Y, Lu L, Lu Z, Bagheri M, Summers RM. *ChestX-ray8: Hospital-scale Chest X-ray Database and Benchmarks on Weakly-Supervised Classification and Localization of Common Thorax Diseases.* IEEE CVPR 2017.

## Ficha de proveniência (regra 5 do `AGENTS.md`)

| Campo | Valor |
|---|---|
| Base | NIH ChestX-ray14 — 112.120 radiografias de tórax de 30.805 pacientes |
| Fonte oficial (página) | [kaggle.com/datasets/nih-chest-xrays/data](https://www.kaggle.com/datasets/nih-chest-xrays/data) |
| Fonte usada no download | Espelho [huggingface.co/datasets/alkzar90/NIH-Chest-X-ray-dataset](https://huggingface.co/datasets/alkzar90/NIH-Chest-X-ray-dataset): os 12 zips `images_001.zip` … `images_012.zip` e o `Data_Entry_2017_v2020.csv` (revisão de 2020 dos metadados publicada pelo NIH) |
| Citação | Wang X, Peng Y, Lu L, Lu Z, Bagheri M, Summers RM. *ChestX-ray8: Hospital-scale Chest X-ray Database and Benchmarks on Weakly-Supervised Classification and Localization of Common Thorax Diseases.* IEEE CVPR 2017. |
| Licença | **CC0: Public Domain**, conforme a página do Kaggle (conferida em 03/12/2026). O cartão do espelho no Hugging Face declara licença `unknown`; o conteúdo é o mesmo dado do NIH. |
| Data de acesso | 03/12/2026 (download pelo notebook 01, execução local) |
| Integridade | Cada imagem baixada passa pela checagem do CRC32 registrado no índice do zip do espelho. Isso garante que o arquivo chegou íntegro, mas não prova que o espelho é idêntico ao zip do Kaggle: não comparamos *hashes* com o Kaggle, que exige login. |
| Diferença de metadados | O `Data_Entry_2017_v2020.csv` já corrige as idades impossíveis do arquivo de 2017 do Kaggle (ex.: 412 anos): na revisão de 2020, nenhuma idade passa de 100 anos. A limpeza do notebook continua ativa para a fonte `kaggle`. |
| Uso | Acadêmico (FIAP, Fase 4); sem aplicação clínica. Dado público anonimizado — atributos usados: idade, sexo e incidência. |
