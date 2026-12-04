"""Fase 4 — compara a AUC da CNN do zero e da ResNet50 no mesmo conjunto de teste.

Bootstrap pareado: reamostra as imagens de teste com reposição (mesma amostra para os dois modelos)
e calcula a diferença de AUC em cada reamostragem. Se o IC 95% inclui o zero, a diferença
entre os modelos não é estatisticamente clara com o tamanho de teste disponível.

Entrada: predicoes_teste.csv gerado pelo notebook 02 (pasta modelos/ do projeto).
Uso:     python scripts/fase-04/compara_auc_bootstrap.py <pasta do projeto>
"""
import sys

import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score

N_BOOTSTRAP, SEED = 2000, 42

pasta = sys.argv[1] if len(sys.argv) > 1 else "CardioIA_Fase4"
df = pd.read_csv(f"{pasta}/modelos/predicoes_teste.csv")
y, p_zero, p_tl = df["rotulo"].to_numpy(), df["prob_cnn_zero"].to_numpy(), df["prob_transfer"].to_numpy()

auc_zero, auc_tl = roc_auc_score(y, p_zero), roc_auc_score(y, p_tl)
rng = np.random.default_rng(SEED)
difs = []
for _ in range(N_BOOTSTRAP):
    i = rng.integers(0, len(y), len(y))
    if y[i].min() == y[i].max():
        continue
    difs.append(roc_auc_score(y[i], p_zero[i]) - roc_auc_score(y[i], p_tl[i]))
ic = np.percentile(difs, [2.5, 97.5])

print(f"Teste: {len(y)} imagens ({int(y.sum())} com cardiomegalia)")
print(f"AUC CNN do zero:      {auc_zero:.4f}")
print(f"AUC Transfer ResNet50: {auc_tl:.4f}")
print(f"Diferença (zero − ResNet50): {auc_zero - auc_tl:+.4f} | IC 95% bootstrap pareado ({N_BOOTSTRAP}x): [{ic[0]:+.4f}; {ic[1]:+.4f}]")
print("A diferença", "NÃO é estatisticamente clara (IC inclui 0)." if ic[0] <= 0 <= ic[1] else "é estatisticamente clara (IC não inclui 0).")
print(f"Correlação entre as probabilidades dos dois modelos: {np.corrcoef(p_zero, p_tl)[0, 1]:.3f}")
