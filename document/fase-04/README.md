# CardioIA · Fase 4 — Coração em Imagens: Diagnóstico com Visão Computacional

## 📚 Graduação ON em Inteligência Artificial · Projeto: Assistente Cardiológico Virtual com Visão Computacional

> Cabeçalho FIAP, integrantes, professores e licença estão no [`README.md` da raiz](../../README.md), que traz também o resumo desta entrega (bloco "Entrega 4").

---

## 👩🏻‍💻 Sobre esta Fase

Na Fase 4, o projeto CardioIA passa a analisar **imagens médicas**. Este documento reúne a atividade da fase, desenvolvida pelo **Grupo Zion** (Cesar Martinho de Azeredo, Carlos Alberto Florindo Costato e Phellype Matheus Giacoia Flaibam Massarente).

---

## 🎯 Objetivo da Fase

- Pré-processar imagens médicas de um dataset público
- Treinar e comparar uma CNN do zero e um modelo com Transfer Learning
- Avaliar com métricas de classificação e tornar a decisão explicável
- Apresentar os resultados num protótipo simples, com reflexão ética sobre o uso de IA na saúde

---

## 📖 Conteúdos Abordados

- Pré-processamento de imagens: conversão de formato, redimensionamento, CLAHE e normalização
- Divisão de dados por paciente e prevenção de *data leakage*
- Redes neurais convolucionais (CNNs), *batch normalization*, *dropout* e *data augmentation*
- Transfer Learning e *fine-tuning* (ResNet50 / VGG16)
- Métricas: acurácia, precisão, recall, especificidade, F1-score, ROC-AUC e matriz de confusão
- Explicabilidade com Grad-CAM
- *Fairness* e vieses em visão computacional
- Integração de modelos com Flask e React Native

---

## 🛠 Tecnologias Utilizadas

- Python, Google Colab
- TensorFlow / Keras, OpenCV, NumPy, Pandas, scikit-learn
- Matplotlib / Seaborn
- Fairlearn
- Flask
- React Native (Expo)

---

## 📂 Projeto Desenvolvido

### 📌 Assistente Cardiológico Virtual com Visão Computacional

**Descrição:**  
Classificação de **cardiomegalia** em radiografias de tórax do NIH ChestX-ray14, comparando uma CNN do zero com Transfer Learning (ResNet50), com Grad-CAM, protótipo web em Flask, análise de *fairness* por sexo e idade e app mobile em React Native.

**Tecnologias utilizadas:**  
- TensorFlow/Keras, OpenCV, Flask, Fairlearn, React Native (Expo)

**Principais aprendizados:**  
- Decisões de pré-processamento (incidência PA, divisão por paciente) pesam tanto quanto a arquitetura
- Transfer Learning nem sempre vence: com ~2.900 imagens de treino, a ResNet50 empatou com uma CNN 20 vezes menor e sofreu mais *overfitting*
- Uma métrica boa não garante que o modelo olha para o lugar certo: o Grad-CAM mostrou atalhos fora do coração
- Métricas médias escondem diferenças de desempenho entre grupos de pacientes

---

## 🗂 Dataset: por que raio-X de tórax do NIH, e não o ECG da Fase 1

O roadmap do projeto previa reaproveitar na Fase 4 as imagens de ECG coletadas na Fase 1. Esta entrega usa radiografias de tórax do **NIH ChestX-ray14**, por três motivos:

- **O enunciado da Fase 4 cita o NIH ChestX-ray14 como exemplo** de dataset público de imagens médicas.
- **O NIH traz idade e sexo dos pacientes**, atributos necessários para a análise de *fairness* do Ir Além 1 da Fase 4. O dataset de ECG da Fase 1 não tem idade, e o sexo só existe impresso na imagem.
- **A cardiomegalia mantém o foco cardiológico do CardioIA:** é o aumento da silhueta cardíaca, achado associado a insuficiência cardíaca, hipertensão e doenças valvares.

Proveniência, citação e arquivos gerados: [`document/datasets/fase-04/README.md`](../datasets/fase-04/README.md).

---

## 📜 Descrição

Na Fase 4, o CardioIA passa a interpretar **imagens médicas**. Construímos um protótipo de Assistente Cardiológico Virtual que analisa uma **radiografia de tórax** e indica se há sinais de **cardiomegalia** — o aumento da silhueta cardíaca, achado associado a insuficiência cardíaca, hipertensão e doenças valvares —, mostrando também *onde* a rede neural "olhou" para decidir.

**Dados.** Usamos o **NIH ChestX-ray14**, dataset público com 112.120 radiografias de 30.805 pacientes, citado no enunciado. Do dataset, selecionamos todas as radiografias em incidência **PA** com cardiomegalia e uma amostra de exames normais (*No Finding*) na proporção 1:2.

**Parte 1 — Pré-processamento.** O pipeline baixa só as imagens selecionadas de um espelho público do NIH no Hugging Face (leitura parcial dos zips por HTTP *Range*, com conferência de CRC32), usa os metadados revisados de 2020, divide treino, validação e teste **por paciente** (evitando que exames do mesmo paciente vazem para o teste), converte cada imagem para tons de cinza, redimensiona para 224×224, aplica **CLAHE** para padronizar o contraste e salva tudo em `.npz` com os metadados. Usamos só a incidência PA porque, na AP, o coração parece maior por efeito de projeção, e a CNN poderia aprender esse atalho em vez da anatomia.

**Parte 2 — Classificação com CNN.** Comparamos duas abordagens no mesmo conjunto de teste:

- **CNN do zero:** 4 blocos convolucionais com *batch normalization*, ~1,2 milhão de parâmetros.
- **Transfer Learning com ResNet50** pré-treinada no ImageNet: primeiro treinamos só a cabeça nova com a base congelada; depois fazemos *fine-tuning* do último bloco convolucional com taxa de aprendizado baixa.

Ambas usam *data augmentation* leve (sem espelhamento, que inverteria a posição do coração) e pesos de classe. O limiar de decisão é escolhido na validação para maximizar o F1-score. Avaliamos com acurácia, precisão, recall, especificidade, F1-score, ROC-AUC e matriz de confusão, e usamos **Grad-CAM** para verificar se o modelo olha para a silhueta cardíaca.

**Protótipo.** Uma interface web em **Flask** recebe a radiografia, aplica o mesmo pré-processamento do treino e exibe a classe, a probabilidade, o limiar e o mapa Grad-CAM, sempre com o aviso de que o sistema é apoio à decisão e não substitui o médico. A mesma aplicação expõe uma API JSON.

**Ir Além.**

- **Ir Além 1 da Fase 4 — Ética e fairness:** analisamos a representatividade do dataset por sexo e faixa etária, calculamos métricas de *fairness* (paridade demográfica, igualdade de oportunidade, *equalized odds*, com intervalo de confiança por *bootstrap*) e testamos uma mitigação por limiares por grupo.
- **Ir Além 2 da Fase 4 — Mobile:** um **app React Native (Expo)** envia a foto da galeria ou da câmera para a API Flask e mostra o resultado com o Grad-CAM.

O trabalho foi feito em grupo de três integrantes, conforme a estrutura recomendada no enunciado.


## 🏗 Arquitetura

```mermaid
flowchart LR
    K[(NIH ChestX-ray14<br/>Kaggle)] --> N1[01_preprocessamento.ipynb<br/>filtro PA · divisão por paciente<br/>cinza · 224×224 · CLAHE]
    N1 --> NPZ[(cardioia_nih_224.npz<br/>+ metadados)]
    NPZ --> N2[02_cnn_classificacao.ipynb<br/>CNN do zero × ResNet50<br/>métricas · Grad-CAM]
    N2 --> M[(cardioia_modelo.keras<br/>config_modelo.json)]
    N2 --> P[(predições de teste<br/>e validação)]
    P --> F1[Ir Além 1<br/>fairness por sexo e idade]
    M --> FL[Protótipo Flask<br/>página web + /api/predict]
    FL <--> APP[Ir Além 2<br/>app React Native]
```


## 📊 Resultados

> Conjunto de teste: 1.281 radiografias de 817 pacientes nunca vistos no treino (427 com cardiomegalia). Números impressos na seção 8 do notebook `02_cnn_classificacao.ipynb`, executado localmente em CPU em 03/12/2026.

| Modelo | Acurácia | Precisão | Recall | Especificidade | F1 | AUC | Limiar |
|---|---|---|---|---|---|---|---|
| CNN do zero (exportada) | 0,831 | 0,696 | 0,874 | 0,809 | 0,775 | 0,908 | 0,16 |
| Transfer ResNet50 | 0,817 | 0,687 | 0,827 | 0,811 | 0,750 | 0,903 | 0,55 |

Matrizes de confusão: CNN do zero com 373 VP, 163 FP, 691 VN e 54 FN; ResNet50 com 353 VP, 161 FP, 693 VN e 74 FN. A diferença de AUC (+0,005) tem IC 95% [−0,011; +0,020] no *bootstrap* pareado ([`scripts/fase-04/compara_auc_bootstrap.py`](../../scripts/fase-04/compara_auc_bootstrap.py)), ou seja, **os dois modelos empatam**.

**Prints das métricas de avaliação** (gerados automaticamente pelo notebook; copiados para `assets/imagens/fase-04/`):

| | |
|---|---|
| ![Curvas de treino](../../assets/imagens/fase-04/parte2_02_curvas_treino.png) | ![Matrizes de confusão](../../assets/imagens/fase-04/parte2_03_matrizes_confusao.png) |
| ![ROC e comparação](../../assets/imagens/fase-04/parte2_04_roc_e_comparacao.png) | ![Tabela de métricas](../../assets/imagens/fase-04/parte2_05_tabela_metricas.png) |

![Grad-CAM](../../assets/imagens/fase-04/parte2_06_gradcam.png)

**Pré-processamento:** ![Etapas](../../assets/imagens/fase-04/parte1_04_etapas_preprocessamento.png)

**Conclusões:** as duas abordagens empataram (AUC 0,908 × 0,903, diferença não significativa). Exportamos a CNN do zero, que é cerca de 20 vezes menor e teve recall maior no limiar escolhido (87,4% contra 82,7%). A ResNet50 mostrou *overfitting* no *fine-tuning* (AUC de treino 0,98 contra 0,89 na validação), e a CNN do zero ainda não tinha convergido em 30 épocas. O Grad-CAM **nem sempre fica sobre a silhueta cardíaca**: em parte dos exemplos ele aponta para pulmão, hilo ou bordas, sinal de que o modelo também usa atalhos. Limitações: rótulos extraídos de laudos por PLN, um único hospital, prevalência artificial de 33% no teste e escolha do modelo exportado feita pela AUC de teste (pela validação a escolha seria a mesma).


## 🌟 Ir Além da Fase 4

### Ir Além 1 da Fase 4 — Ética e Governança em Visão Computacional

Analisamos se o classificador de cardiomegalia da Parte 2 funciona igualmente bem para **homens e mulheres** e para **três faixas etárias** (< 40, 40–59 e ≥ 60 anos), os únicos atributos sensíveis do NIH ChestX-ray14.

- **Limitações do dataset:** desbalanceamento de classes, representatividade por sexo e idade, rótulos extraídos de laudos por PLN, centro único, ausência de raça/etnia e idades inválidas.
- **Métricas de fairness (Fairlearn):** recall, FPR, precisão e AUC por grupo; diferença e razão de paridade demográfica; diferença de igualdade de oportunidade com IC 95% por *bootstrap*; diferença de *equalized odds*. Priorizamos igualdade de oportunidade porque o risco central numa triagem é o **subdiagnóstico** de um grupo.
- **Mitigação:** limiares por grupo ajustados na validação para igualar o recall, avaliados no teste, com discussão do custo (mais falsos positivos) e das implicações éticas.

**Resultados:** não há disparidade estatisticamente clara por sexo (recall F 0,899 × M 0,845, IC da diferença inclui 0). O grupo mais prejudicado é o de **60 anos ou mais** (recall 0,807 contra 0,903 no grupo 40–59, IC no limite do zero). Os limiares por grupo reduziram a diferença de recall por idade de 0,096 para 0,053, com mais falsos positivos (FPR 0,191 → 0,207).

Entregáveis: [`03_fairness_vieses.ipynb`](../../notebooks/fase-04/ir-alem-1/03_fairness_vieses.ipynb) e [`relatorio_fairness.md`](ir-alem-1/relatorio_fairness.md) (até duas páginas).

### Ir Além 2 da Fase 4 — Integração com aplicativo mobile

App **React Native (Expo SDK 58)** com uma tela: o usuário escolhe a radiografia na galeria ou fotografa com a câmera, toca em **Analisar** e vê a classe, a probabilidade com o limiar de decisão, a mensagem de orientação e o mapa **Grad-CAM**. O app consome o endpoint `POST /api/predict` do backend **Flask** da entrega principal ([`src/fase-04/app-flask`](../../src/fase-04/app-flask)), que carrega o modelo treinado.

```mermaid
sequenceDiagram
    participant U as Usuário
    participant A as App React Native
    participant F as Flask /api/predict
    participant M as CNN (Keras)
    U->>A: escolhe ou fotografa a radiografia
    A->>F: POST multipart (campo "imagem")
    F->>F: cinza → 224×224 → CLAHE
    F->>M: inferência + Grad-CAM
    M-->>F: probabilidade e mapa de ativação
    F-->>A: JSON (classe, probabilidade, limiar, gradcam_png)
    A-->>U: resultado + mapa de calor + aviso médico
```

Entregáveis: [`src/fase-04/ir-alem-2-mobile/cardioia-mobile`](../../src/fase-04/ir-alem-2-mobile/cardioia-mobile) e vídeo de até 3 minutos.

**Teste:** o app foi testado no **Expo Go em um emulador Android** (API 36), com o Flask rodando no computador (`http://10.0.2.2:5000`): o exame com cardiomegalia deu 96,2% e o exame normal deu 0,4%, os mesmos valores do notebook. O teste revelou que o `fetch` do Expo SDK 58 não aceita mais o formato antigo `{ uri, name, type }` no `FormData`; o app agora envia a imagem como `File` do `expo-file-system`.

**Decisões técnicas do app:** Expo foi escolhido para rodar o app no celular pelo **Expo Go**, sem compilar APK. O endereço do servidor é editável na própria tela, porque o IP do computador muda conforme a rede. O app não guarda nenhuma imagem.


## 📁 Estrutura de pastas

O repositório é organizado **por função**, com uma subpasta `fase-04/` em cada pasta (ver seção 3 do `AGENTS.md`). Os arquivos da Fase 4 ficam em:

- <b>document/fase-04/</b>: este guia e [`relatorio_preprocessamento.md`](relatorio_preprocessamento.md) (relatório de 1–2 páginas da Parte 1).
  - `ir-alem-1/`: [`relatorio_fairness.md`](ir-alem-1/relatorio_fairness.md) (relatório de *fairness* do Ir Além 1 da Fase 4).

- <b>document/datasets/fase-04/</b>: os dados não são versionados (o NIH tem ~45 GB); ver [`README.md`](../datasets/fase-04/README.md) para obtê-los e para a proveniência.

- <b>notebooks/fase-04/</b>:
  - [`01_preprocessamento.ipynb`](../../notebooks/fase-04/01_preprocessamento.ipynb) — Parte 1 (Google Colab).
  - [`02_cnn_classificacao.ipynb`](../../notebooks/fase-04/02_cnn_classificacao.ipynb) — Parte 2: CNN do zero, transfer learning, métricas e Grad-CAM (Colab com GPU).
  - `ir-alem-1/`: [`03_fairness_vieses.ipynb`](../../notebooks/fase-04/ir-alem-1/03_fairness_vieses.ipynb) (Ir Além 1 da Fase 4).

- <b>src/fase-04/</b>:
  - [`app-flask/`](../../src/fase-04/app-flask) — protótipo web e API usada pelo app mobile.
  - [`ir-alem-2-mobile/cardioia-mobile/`](../../src/fase-04/ir-alem-2-mobile/cardioia-mobile) — app React Native (`App.js`, `app.json`, `package.json`) do Ir Além 2 da Fase 4.

- <b>scripts/fase-04/</b>: [`compara_auc_bootstrap.py`](../../scripts/fase-04/compara_auc_bootstrap.py) (IC da diferença de AUC entre os dois modelos).

- <b>assets/imagens/fase-04/</b>: prints das figuras e métricas gerados pelos notebooks (versionados).

- <b>requirements-fase-04.txt</b> (raiz): dependências do protótipo Flask.


## 📎 Links e Observações

- <b>Listagem de Links</b>:
  - Dataset: [NIH ChestX-ray14 no Kaggle](https://www.kaggle.com/datasets/nih-chest-xrays/data)
  - Notebooks no Colab (opcional, os notebooks versionados já têm as saídas): `COLE_O_LINK_DO_COLAB_01` · `COLE_O_LINK_DO_COLAB_02` <!-- TODO(humano) -->
  - Vídeo do Ir Além 2 da Fase 4 — app mobile (YouTube, não listado, 2 min 19 s): `COLE_O_LINK_AQUI` <!-- TODO(humano) -->
  - Modelo treinado: versionado em [`src/fase-04/app-flask/modelo/`](../../src/fase-04/app-flask/modelo) (CNN do zero, 4,8 MB).

- <b>Explicação de decisões técnicas</b>: incidência só PA (evita o atalho AP/PA); divisão por paciente com a lista oficial de teste do NIH; CLAHE para padronizar contraste; normalização dentro do modelo para o protótipo reproduzir o treino; *augmentation* sem espelhamento horizontal; limiar escolhido na validação; Grad-CAM para explicabilidade. Detalhes em [`relatorio_preprocessamento.md`](relatorio_preprocessamento.md) e nos textos dos notebooks.

- <b>Observações Gerais</b>: protótipo acadêmico. **Não deve ser usado para diagnóstico**; o resultado é apoio à decisão e o laudo é sempre do médico.


## 🔧 Como executar o código

### 1. Notebooks (Google Colab)

1. Abra `notebooks/fase-04/01_preprocessamento.ipynb` no Colab (*Arquivo → Fazer upload de notebook* ou *Abrir do GitHub*).
2. Execute tudo. Com a fonte padrão (`FONTE_DADOS = "huggingface"`), o notebook baixa só as 4.689 imagens usadas (~1,9 GB) por HTTP *Range*, sem login: ~8 min de download + ~1 min de processamento. O resultado fica em `MyDrive/CardioIA_Fase4/`.
   - Para usar o zip completo do Kaggle (~45 GB), troque para `FONTE_DADOS = "kaggle"`, crie um token no Kaggle (*Settings → API → Create New Token*) e cadastre `KAGGLE_USERNAME` e `KAGGLE_KEY` nos **Secrets** (ícone 🔑) do Colab.
3. Abra `notebooks/fase-04/02_cnn_classificacao.ipynb`, ative a GPU (*Ambiente de execução → Alterar o tipo → T4 GPU*) e execute tudo (~20–40 min com GPU; em CPU levou ~2 h).
4. Copie os prints de `MyDrive/CardioIA_Fase4/prints/` para `assets/imagens/fase-04/` e salve os notebooks **com as saídas** no repositório.

**Execução local (sem Colab).** Os notebooks versionados foram executados assim, em CPU, com o ambiente do `requirements-fase-04.txt` mais as bibliotecas de análise:

```bash
pip install -r requirements-fase-04.txt pandas==2.2.2 seaborn scikit-learn fairlearn tabulate tqdm jupyter
export CARDIOIA_PASTA=/caminho/para/CardioIA_Fase4      # Windows (PowerShell): $env:CARDIOIA_PASTA="C:\CardioIA_Fase4"
jupyter nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=-1 notebooks/fase-04/01_preprocessamento.ipynb
jupyter nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=-1 notebooks/fase-04/02_cnn_classificacao.ipynb
jupyter nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=-1 notebooks/fase-04/ir-alem-1/03_fairness_vieses.ipynb
```

`CARDIOIA_PASTA` faz o papel de `MyDrive/CardioIA_Fase4/`: dados, prints e modelos ficam lá, fora do Git.

### 2. Protótipo Flask

Pré-requisitos: Python 3.12 (versão travada do repositório, ver seção 7 do `AGENTS.md`).

```bash
# na raiz do repositório
python -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements-fase-04.txt                # TensorFlow na mesma versão do Colab
# o modelo (cardioia_modelo.keras + config_modelo.json) já está versionado em src/fase-04/app-flask/modelo/
python src/fase-04/app-flask/app.py
```

Abra <http://localhost:5000>, envie uma radiografia PA e veja o resultado. API: `POST /api/predict` com o campo `imagem` (multipart) e `GET /api/health`.

### 3. Ir Além 1 da Fase 4 — Fairness

Depois de executar o notebook `02_cnn_classificacao.ipynb`, abra `notebooks/fase-04/ir-alem-1/03_fairness_vieses.ipynb` no Colab (sem GPU) e execute tudo. Os prints vão para `MyDrive/CardioIA_Fase4/prints/iralem1_*.png`, e os valores da seção 5 do notebook são os do relatório.

### 4. Ir Além 2 da Fase 4 — Mobile

Pré-requisitos: Node.js 20+ e o app **Expo Go** (versão compatível com o SDK 58) no celular, na mesma rede Wi-Fi do computador.

1. Suba o backend: `python src/fase-04/app-flask/app.py` (ele escuta em `0.0.0.0:5000`).
2. Descubra o IP do computador na rede (`ipconfig` no Windows, `ipconfig getifaddr en0` no macOS, `hostname -I` no Linux).
3. Rode o app:

```bash
cd src/fase-04/ir-alem-2-mobile/cardioia-mobile
npm install
npx expo start
```

4. Leia o QR code com o Expo Go. Na tela do app, troque o endereço do servidor para `http://SEU_IP:5000`. Também é possível fixá-lo num arquivo `.env` com `EXPO_PUBLIC_API_URL=http://SEU_IP:5000`.
5. Escolha uma radiografia e toque em **Analisar imagem**.

Se o celular não alcançar o computador, confira se o firewall libera a porta 5000. Para testar no navegador, use `npx expo start --web`.

**Roteiro sugerido para o vídeo (até 3 min):** mostrar o Flask rodando (0:00–0:20) → abrir o app e configurar o servidor (0:20–0:40) → analisar uma radiografia com cardiomegalia e explicar classe, probabilidade, limiar e Grad-CAM (0:40–1:40) → analisar um exame normal (1:40–2:30) → mostrar rapidamente o código da chamada à API e encerrar com o aviso médico (2:30–3:00).


## 🧠 Competências Desenvolvidas

Ao final desta fase, consolidamos:

- ✔️ Construção de pipelines de pré-processamento de imagens médicas
- ✔️ Treino, avaliação e comparação de CNNs
- ✔️ Explicabilidade e análise ética de modelos de visão computacional
- ✔️ Integração de modelos em aplicações web e mobile
- ✔️ Documentação técnica e trabalho em equipe


## 🗃 Histórico de lançamentos

Registrado no histórico do [`README.md` da raiz](../../README.md) como versão **0.4.0**:

* 0.4.0 - 03/12/2026
    * Fase 4: pré-processamento do NIH ChestX-ray14, CNN do zero e transfer learning (ResNet50), Grad-CAM, protótipo Flask, análise de *fairness* e app React Native.
    * Ir Além 1 da Fase 4 (fairness) e Ir Além 2 da Fase 4 (app React Native integrado ao Flask).


## 📋 Licença

Ver a seção "Licença" do [`README.md` da raiz](../../README.md) (modelo Git FIAP, CC BY 4.0).
