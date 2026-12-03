"""
CardioIA · Fase 4 — Protótipo do Assistente Cardiológico Virtual (Flask)

Recebe uma radiografia de tórax, aplica o MESMO pré-processamento da Parte 1
(tons de cinza → 224×224 com INTER_AREA → CLAHE), classifica com a CNN treinada
na Parte 2 e devolve a probabilidade de cardiomegalia com um mapa Grad-CAM.

Rotas
  GET  /              página web com upload e resultado
  POST /analisar      envio pelo formulário da página
  POST /api/predict   API JSON usada pelo app mobile (Ir Além 2)
  GET  /api/health    verificação de saúde
"""
import base64
import json
import os
import time

import cv2
import numpy as np
from flask import Flask, jsonify, render_template, request

PASTA_MODELO = os.environ.get("CARDIOIA_MODELO", os.path.join(os.path.dirname(__file__), "modelo"))
EXTENSOES = {"png", "jpg", "jpeg", "bmp", "webp"}

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024  # 10 MB

# ---------------------------------------------------------------- modelo
config, modelo, grad_model, erro_carga = None, None, None, None
try:
    import keras
    import tensorflow as tf

    with open(os.path.join(PASTA_MODELO, "config_modelo.json"), encoding="utf-8") as f:
        config = json.load(f)
    modelo = keras.models.load_model(os.path.join(PASTA_MODELO, config["arquivo"]), compile=False)
    grad_model = keras.Model(modelo.inputs, [modelo.get_layer(config["camada_gradcam"]).output, modelo.output])
    clahe = cv2.createCLAHE(clipLimit=config.get("clahe_clip", 2.0), tileGridSize=tuple(config.get("clahe_grade", (8, 8))))
except Exception as e:  # o app sobe mesmo sem modelo e explica o que falta
    erro_carga = f"{type(e).__name__}: {e}"


# ---------------------------------------------------------------- pré-processamento (igual à Parte 1)
def preprocessar(conteudo: bytes) -> np.ndarray:
    img = cv2.imdecode(np.frombuffer(conteudo, np.uint8), cv2.IMREAD_GRAYSCALE)
    if img is None:
        raise ValueError("Não foi possível ler a imagem. Envie um PNG ou JPG.")
    tamanho = config["img_size"]
    img = cv2.resize(img, (tamanho, tamanho), interpolation=cv2.INTER_AREA)
    if config.get("clahe", True):
        img = clahe.apply(img)
    return img.astype(np.uint8)


def png_base64(img_bgr_ou_cinza: np.ndarray) -> str:
    ok, buf = cv2.imencode(".png", img_bgr_ou_cinza)
    return base64.b64encode(buf.tobytes()).decode()


def analisar_imagem(conteudo: bytes) -> dict:
    inicio = time.time()
    img = preprocessar(conteudo)
    x = tf.convert_to_tensor(img[None, ..., None].astype("float32"))
    with tf.GradientTape() as tape:
        mapas, prob = grad_model(x, training=False)
        alvo = prob[:, 0]
    grads = tape.gradient(alvo, mapas)
    pesos = tf.reduce_mean(grads, axis=(0, 1, 2))
    cam = tf.nn.relu(tf.reduce_sum(mapas[0] * pesos, axis=-1)).numpy()
    cam = cv2.resize(cam / (cam.max() + 1e-8), (img.shape[1], img.shape[0]))
    calor = cv2.applyColorMap(np.uint8(255 * cam), cv2.COLORMAP_JET)
    sobreposicao = cv2.addWeighted(cv2.cvtColor(img, cv2.COLOR_GRAY2BGR), 0.6, calor, 0.4, 0)

    p = float(prob[0, 0])
    limiar = float(config["limiar"])
    positivo = p >= limiar
    return {
        "classe": config["classes"][int(positivo)],
        "probabilidade": round(p, 4),
        "limiar": limiar,
        "sugere_cardiomegalia": bool(positivo),
        "mensagem": (
            "O modelo encontrou padrões compatíveis com cardiomegalia (coração aumentado). "
            "Recomenda-se avaliação por um médico e exames complementares, como o ecocardiograma."
            if positivo else
            "O modelo não encontrou padrões compatíveis com cardiomegalia nesta imagem."
        ),
        "aviso": "Protótipo acadêmico de apoio à decisão. Não substitui o laudo de um médico.",
        "imagem_processada_png": png_base64(img),
        "gradcam_png": png_base64(sobreposicao),
        "modelo": config["modelo"],
        "metricas_teste": config.get("metricas_teste", {}),
        "tempo_ms": int((time.time() - inicio) * 1000),
    }


def ler_upload():
    arquivo = request.files.get("imagem")
    if arquivo is None or arquivo.filename == "":
        raise ValueError("Nenhuma imagem enviada (campo 'imagem').")
    ext = arquivo.filename.rsplit(".", 1)[-1].lower() if "." in arquivo.filename else ""
    if ext not in EXTENSOES:
        raise ValueError(f"Formato .{ext} não suportado. Use PNG, JPG, BMP ou WEBP.")
    return arquivo.read()


# ---------------------------------------------------------------- rotas
@app.after_request
def cors(resposta):
    if request.path.startswith("/api/"):
        resposta.headers["Access-Control-Allow-Origin"] = "*"
        resposta.headers["Access-Control-Allow-Headers"] = "Content-Type"
    return resposta


@app.get("/")
def inicio():
    return render_template("index.html", config=config, erro_carga=erro_carga, resultado=None, erro=None)


@app.post("/analisar")
def analisar_form():
    if erro_carga:
        return render_template("index.html", config=config, erro_carga=erro_carga, resultado=None, erro=None), 503
    try:
        resultado = analisar_imagem(ler_upload())
        return render_template("index.html", config=config, erro_carga=None, resultado=resultado, erro=None)
    except ValueError as e:
        return render_template("index.html", config=config, erro_carga=None, resultado=None, erro=str(e)), 400


@app.post("/api/predict")
def api_predict():
    if erro_carga:
        return jsonify(erro="Modelo não carregado. Veja src/fase-04/app-flask/modelo/LEIA-ME.md", detalhe=erro_carga), 503
    try:
        return jsonify(analisar_imagem(ler_upload()))
    except ValueError as e:
        return jsonify(erro=str(e)), 400


@app.get("/api/health")
def health():
    return jsonify(status="ok" if not erro_carga else "sem_modelo",
                   modelo=config["modelo"] if config else None, erro=erro_carga)


@app.errorhandler(413)
def muito_grande(_):
    return jsonify(erro="Imagem maior que 10 MB."), 413


if __name__ == "__main__":
    # host 0.0.0.0 permite que o celular (app mobile) acesse pela rede Wi-Fi local
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)), debug=False)
