# Pasta do modelo

Os dois arquivos desta pasta foram gerados no final do notebook [`02_cnn_classificacao.ipynb`](../../../../notebooks/fase-04/02_cnn_classificacao.ipynb) e estão versionados:

- `cardioia_modelo.keras`: **CNN do zero** (~1,2 milhão de parâmetros), escolhida por ter a maior AUC no teste (0,908 contra 0,903 da ResNet50; a diferença não é estatisticamente clara).
- `config_modelo.json`: tamanho da imagem, CLAHE, limiar de decisão (0,157) e camada do Grad-CAM (`conv_final`).

O `.keras` tem 4,8 MB porque foi salvo **só para inferência**: carregado com `compile=False` e salvo de novo, sem o estado do otimizador. As predições ficaram idênticas às do notebook. Se você treinar de novo e exportar a ResNet50 (~95 MB), lembre que o GitHub alerta acima de 50 MB e recusa acima de 100 MB: use [Git LFS](https://git-lfs.com) ou publique o modelo no Google Drive e coloque o link no README.

Dependências do app (na raiz do repositório): `pip install -r requirements-fase-04.txt`. O arquivo trava o TensorFlow na versão do Colab, para que um `.keras` treinado lá abra aqui.
