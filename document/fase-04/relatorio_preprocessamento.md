# Relatório — Pipeline de pré-processamento das imagens

**CardioIA · Fase 4 · Parte 1** · Grupo Zion — Cesar Martinho de Azeredo (RM568140), Carlos Alberto Florindo Costato (RM567005), Phellype Matheus Giacoia Flaibam Massarente (RM566826)

Notebook: [`notebooks/fase-04/01_preprocessamento.ipynb`](../../notebooks/fase-04/01_preprocessamento.ipynb) · Figuras: [`assets/imagens/fase-04/parte1_*.png`](../../assets/imagens/fase-04/)

## 1. Dataset e problema

Usamos o **NIH ChestX-ray14** (página oficial no Kaggle, licença CC0; download pelo espelho público no Hugging Face com os zips originais do NIH), com 112.120 radiografias de tórax de 30.805 pacientes, 14 achados extraídos dos laudos e metadados de idade, sexo e incidência. Do ponto de vista do CardioIA, o achado relevante é a **cardiomegalia** (coração aumentado), associada a insuficiência cardíaca, hipertensão e valvopatias. Definimos um problema **binário**: cardiomegalia (com ou sem outros achados) × *No Finding* (exame normal). Excluímos as imagens com outros achados e sem cardiomegalia, para que a classe negativa seja um exame de fato normal.

## 2. Etapas do pipeline e justificativas

| # | Etapa | Escolha | Justificativa |
|---|---|---|---|
| 1 | Leitura | Só o **índice** de cada um dos 12 zips do NIH é lido; as imagens escolhidas são baixadas por HTTP *Range* e conferidas pelo CRC32 do zip (alternativa: zip completo do Kaggle) | Evita baixar e extrair ~45 GB: só 4.689 imagens (1,94 GB) são usadas, e o download levou 7,6 min. |
| 2 | Limpeza dos metadados | Idades > 100 anos → "desconhecida" | O CSV de 2017 do Kaggle tem erros de digitação (ex.: 412 anos), que afetariam a análise de *fairness*. A revisão de 2020 do NIH, usada aqui, já os corrige (0 casos); a regra fica ativa para a fonte Kaggle. |
| 3 | Filtro de incidência | Só **PA** | Na incidência AP (paciente deitado, no leito) o coração parece maior por projeção e os pacientes são mais graves. Misturar PA e AP permitiria à CNN aprender "é AP" em vez de "o coração está aumentado" (*shortcut learning*). |
| 4 | Balanceamento | Todos os positivos + negativos amostrados na proporção **1:2** | Cardiomegalia é ~2,5% do dataset. 1:2 reduz o desbalanceamento extremo sem descartar todos os normais; o restante é compensado com pesos de classe no treino. |
| 5 | Divisão | **Por paciente**: teste = lista oficial do NIH; validação = 15% dos pacientes restantes (`GroupShuffleSplit`) | Um paciente tem vários exames; se aparecesse no treino e no teste, o modelo "reconheceria o paciente" (*data leakage*). A lista oficial permite comparar com a literatura. Há um `assert` que garante zero pacientes em comum. |
| 6 | Conversão de formato | PNG 1024×1024 (parte em RGBA) → **tons de cinza, 1 canal, `uint8`** | Raio-X é monocromático; padroniza imagens salvas com 1 ou 4 canais e reduz a memória. |
| 7 | Redimensionamento | **224×224** com `INTER_AREA` | Tamanho de entrada das redes pré-treinadas no ImageNet (ResNet50/VGG16). `INTER_AREA` é a interpolação indicada para redução, pois evita serrilhado. As imagens já são quadradas: não há distorção. |
| 8 | Realce de contraste | **CLAHE** (clip 2,0, grade 8×8) | Equipamentos e exposições diferentes geram contraste variado. O CLAHE equaliza localmente e realça a silhueta cardíaca e o mediastino sem amplificar o ruído como a equalização global (ver [`parte1_05_histograma_clahe.png`](../../assets/imagens/fase-04/parte1_05_histograma_clahe.png)). |
| 9 | Normalização | Guardado em [0, 255]; normalizado **dentro do modelo** (÷255 na CNN do zero; subtração da média do ImageNet no transfer learning). Estatísticas de intensidade calculadas **só no treino** | Guardar em `uint8` ocupa 4× menos espaço. Colocar a normalização como camada garante que o protótipo Flask aplique exatamente a mesma transformação do treino. |
| 10 | Armazenamento | `.npz` comprimido + CSVs de metadados + `config_preprocessamento.json` | Um arquivo para carregar na Parte 2; os metadados permitem rastrear cada imagem e fazer a análise de *fairness*; o JSON registra todos os parâmetros para reprodutibilidade. |

O *data augmentation* (rotação ±10°, translação 5%, zoom 10%, contraste 10%, **sem espelhamento**, porque espelhar colocaria o coração do lado direito) é aplicado só no treino, na Parte 2.

## 3. Base resultante

| Conjunto | Cardiomegalia | Sem achados | Total | Pacientes | % cardiomegalia |
|---|---|---|---|---|---|
| Treino | 960 | 1.920 | 2.880 | 2.538 | 33,3% |
| Validação | 176 | 352 | 528 | 456 | 33,3% |
| Teste | 427 | 854 | 1.281 | 817 | 33,3% |

Do dataset completo, 1.563 radiografias PA têm cardiomegalia e 39.302 são PA sem achados; todos os positivos entram e os negativos são sorteados na proporção 1:2 dentro de cada conjunto. Nenhum paciente aparece em mais de um conjunto (verificado por `assert`). Média de intensidade no treino (escala 0–1): **0,5458**; desvio: **0,2645**. A base final tem 4.689 imagens 224×224 `uint8` (235 MB em memória, 198 MB no `.npz` comprimido).

## 4. Limitações

Os rótulos do NIH foram extraídos dos laudos por processamento de linguagem natural, com ruído; a base vem de um único hospital norte-americano; e a prevalência no teste (~33%) é artificial, maior que a real. Essas limitações são discutidas no Ir Além 1.
