# CardioIA · Fase 3 — Monitoramento Contínuo: IoT no Peito do Paciente

> Cabeçalho FIAP, integrantes, professores e licença estão no [`README.md` da raiz](../../README.md), que traz também o resumo desta entrega (bloco "Entrega 3").

> ⚠️ Projeto acadêmico, com dados simulados ou públicos anonimizados. Nada aqui serve para decisão clínica.

## Sobre a fase

A Fase 3 simula um **wearable** que acompanha o paciente fora do hospital e percorre o fluxo completo de dados em IoT: **captura → processamento → transmissão → visualização → alerta**.

- **Edge (ESP32 no Wokwi):** DHT22, botão de batimentos e MPU6050; alertas decididos no próprio dispositivo e fila de até 4.000 amostras quando fica sem conexão.
- **Fog (Node-RED):** reavalia os limites, recoloca os dados recuperados no horário certo e avisa quando as leituras param de chegar.
- **Cloud (HiveMQ):** transporta a telemetria por MQTT.
- **Ir Além 1 da Fase 3:** API REST em Python com lógica de risco e e-mail automático.
- **Ir Além 2 da Fase 3:** regressão logística × rede neuromórfica LIF em batimentos reais do MIT-BIH.

## Onde está

A fase foi desenvolvida originalmente no repositório [`Phemassa/CardioIA_Conectada`](https://github.com/Phemassa/CardioIA_Conectada), que é o link entregue no portal da FIAP e continua inalterado. Aqui ela entra como **bloco autocontido**, com histórico de commits e autoria preservados (`git subtree`), em:

**[`src/fase-03/cardioia-conectada/`](../../src/fase-03/cardioia-conectada/)** — README completo em [`src/fase-03/cardioia-conectada/README.md`](../../src/fase-03/cardioia-conectada/README.md).

O bloco mantém a estrutura original (`firmware/`, `dashboard/`, `services/`, `tests/`, `scripts/`, `notebooks/`, `docs/`, `assets/`), o próprio `requirements.txt` e o próprio `.gitignore`, porque o código calcula caminhos a partir da raiz do projeto original. Por isso a Fase 3 é a exceção à organização por função deste repositório (ver seção 1 do `AGENTS.md`).

| Entregável | Onde |
|---|---|
| Parte 1 — Edge Computing (firmware ESP32) | [`firmware/sketch`](../../src/fase-03/cardioia-conectada/firmware/sketch) · [relatório](../../src/fase-03/cardioia-conectada/docs/RELATORIO_PARTE_1.md) |
| Parte 2 — Fog/Cloud (dashboard Node-RED) | [`dashboard/node-red`](../../src/fase-03/cardioia-conectada/dashboard/node-red) · [relatório](../../src/fase-03/cardioia-conectada/docs/RELATORIO_PARTE_2.md) |
| Ir Além 1 da Fase 3 — API REST e e-mail | [`services`](../../src/fase-03/cardioia-conectada/services) · [relatório](../../src/fase-03/cardioia-conectada/docs/RELATORIO_IR_ALEM_1.md) |
| Ir Além 2 da Fase 3 — séries temporais (LR × LIF) | [notebook](../../src/fase-03/cardioia-conectada/notebooks/ir_alem_2_series_temporais.ipynb) · [relatório](../../src/fase-03/cardioia-conectada/docs/RELATORIO_IR_ALEM_2.md) |
| Projeto no Wokwi | https://wokwi.com/projects/479712047921435649 |
| Vídeo do Ir Além 2 (YouTube, não listado) | https://www.youtube.com/watch?v=HavGiwZKTMc |

## Como executar

Todos os comandos rodam **dentro do bloco**, que é a raiz do projeto original:

```bash
cd src/fase-03/cardioia-conectada
pip install -r requirements.txt
pytest tests
g++ -std=c++17 tests/test_edge_logic.cpp -o test_edge && ./test_edge
```

Firmware, dashboard, API e notebook: seção "Setup Rápido" do [README do bloco](../../src/fase-03/cardioia-conectada/README.md).

## O que mudou na importação

- O vídeo `video/cardioia_ir_alem_2.mp4` (9,4 MB) foi **retirado do histórico importado** (regra 2 do `AGENTS.md`: nada acima de ~5 MB no Git); o link do YouTube acima o substitui. Por isso, os 3 últimos commits importados têm hashes diferentes dos do repositório original; os 15 anteriores são idênticos.
- Nenhuma linha de código ou documentação do bloco foi alterada.
