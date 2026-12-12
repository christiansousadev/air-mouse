# AirMouse · Mouse virtual com as mãos

Uma pinça curta seleciona o cartão. Uma pinça longa o transporta até o destino. O simulador decide qual operação executar usando a duração e o deslocamento, mesmo sem webcam.

![Demonstração sintética](docs/demo.gif)

## Rodar a demonstração

Com Python 3.12 e PowerShell, abra esta pasta. A demonstração funciona com os dados sintéticos versionados e dispensa webcam. O preparo inicial baixa dependências.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m air_mouse demo --sem-janela
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m air_mouse demo
```

O cenário começa pausado. Confira em `saida/mesa.json` um clique, um arrasto até (800, 450), três passos de rolagem e controle em pausa. `saida/eventos.json` mostra o instante de cada ação. Use `demo --midia --sem-janela` para renderizar a captura e o GIF a partir da mesma sequência.

| Movimento | Comportamento |
|---|---|
| Punho fechado por 700 ms | Alterna pausa uma vez até abrir a mão. |
| Indicador | Move o cursor na área calibrada. |
| Pinça sob 350 ms | Clica se o deslocamento for de até 12 pixels. |
| Pinça mantida por 350 ms | Pressiona, arrasta e solta quando a mão abre. |
| Dois dedos | Rola um passo a cada 24 pixels verticais. |

O arquivo `air_mouse/gestos.py` controla a transição entre gestos. A mesa em `air_mouse/mesa.py` converte eventos em ações locais e entrega o mesmo contrato ao adaptador opcional do sistema. Uma ausência da mão de 250 ms pausa o controle e solta o botão.

## Câmera opcional

Instale as dependências adicionais e guarde o modelo oficial do MediaPipe em `modelos/mao.task` dentro da pasta do projeto. Os comandos abaixo fazem o download uma vez. A captura e a interpretação ocorrem no computador.

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-camera.txt
New-Item -ItemType Directory -Path modelos -Force | Out-Null
Invoke-WebRequest -Uri 'https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task' -OutFile 'modelos/mao.task'
.\.venv\Scripts\python.exe -m air_mouse calibrar --camera 0 --mao direita
.\.venv\Scripts\python.exe -m air_mouse camera --camera 0 --ganho 1 --suavizacao 0.4
```

Aponte para cada canto indicado e use Espaço após dez leituras estáveis. A mão escolhida e os limites são guardados em `local/calibracao.json`. Use `--mao esquerda` ou outro índice de câmera, se necessário. Um ganho maior amplia o alcance. Suavização mais perto de 1 acompanha movimentos rápidos.

A prévia mostra o controle no simulador. Para acionar o cursor principal do sistema, acrescente `--controlar-sistema` ao comando de câmera e confirme a janela. Abra o controle com o punho. Feche-o novamente para pausar ou use o botão da janela. Pressione Esc com a janela em foco para sair.

## Verificação e limites

Os testes usam o relógio da sequência sintética. Os resultados de referência são determinísticos. Luz, enquadramento e resolução da câmera afetam o uso ao vivo. A validação automatizada cobre os dados simulados e preserva o controle do computador. A sessão com câmera e os atalhos reais precisam ser conferidos no equipamento de destino.

[Captura da interface](docs/tela.png) · [Exemplos de entrada](dados/exemplo) · [Resultados esperados](dados/esperados)
