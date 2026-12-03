# Pasta do modelo

Copie para esta pasta os dois arquivos gerados no final do notebook [`02_cnn_classificacao.ipynb`](../../../../notebooks/fase-04/02_cnn_classificacao.ipynb)
(ficam em `MyDrive/CardioIA_Fase4/modelos/` no Google Drive):

- `cardioia_modelo.keras` — melhor modelo (maior AUC no teste)
- `config_modelo.json` — tamanho da imagem, CLAHE, limiar de decisão e camada do Grad-CAM

O arquivo `.keras` tem ~95 MB (ResNet50). O GitHub recusa arquivos acima de 100 MB e alerta acima de 50 MB;
se passar do limite, use [Git LFS](https://git-lfs.com) ou publique o modelo no Google Drive e coloque o link no README.

Dependências do app (na raiz do repositório): `pip install -r requirements-fase-04.txt` — trava o TensorFlow na versão do Colab, para que o `.keras` treinado lá abra aqui.
