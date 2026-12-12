# AirMouse · Mouse virtual com as mãos

[![Read in English](docs/readme-en.svg)](README.md)

Uma pinça curta produz um clique sobre o cartão. Manter a mesma pinça inicia um arrasto. O AirMouse usa a duração e o deslocamento do gesto para decidir qual evento enviar. A demonstração acontece em uma mesa virtual, onde é possível conferir o resultado sem mover o ponteiro do sistema.

![Reprodução de um clique, um arrasto de cartão e três passos de rolagem na mesa virtual](docs/demo.gif)

## Executar a reprodução sem câmera

Abra o PowerShell na raiz do repositório com Python 3.12 disponível como `python`. A primeira instalação baixa as dependências. A reprodução usa tempos e coordenadas sintéticas e roda localmente.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m air_mouse demo --sem-janela
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m air_mouse demo
```

O primeiro comando de demonstração roda sem janela. O último abre a reprodução em PySide6. Use **Reiniciar** para repetir. A [sequência de entrada](dados/exemplo/mesa.jsonl) começa pausada e move o cartão de (500, 300) até **(800, 450)** em uma mesa lógica de 1.000 × 600.

- `saida/mesa.json` · Confira um clique, um arrasto, três passos de rolagem e a pausa final com o [gabarito](dados/esperados/mesa.json). O botão deve estar solto.
- `saida/eventos.json` · Confira o instante do clique, da pressão, da soltura e da rolagem. O registro omite o movimento contínuo do cursor.

![Posição do cartão durante o arrasto sintético no simulador AirMouse](docs/tela.png)

## Regras dos gestos

| Gesto | Ação |
|---|---|
| Punho fechado por 700 ms | Alternar a pausa uma vez. Desfaça a pose para permitir outra troca. |
| Indicador | Mover o cursor dentro da área calibrada. |
| Pinça de menos de 350 ms | Clicar se o ponteiro se deslocou no máximo 12 pixels lógicos. |
| Pinça mantida por pelo menos 350 ms | Pressionar no ponto inicial, arrastar e soltar quando os dedos se separarem. |
| Dois dedos | Rolar um passo a cada 24 pixels verticais. |

O [motor de gestos](air_mouse/gestos.py) usa limites distintos para fechar e abrir a pinça, reduzindo cliques extras por tremor. Após 250 ms sem a mão, o controle pausa e solta o botão. O [adaptador da mesa](air_mouse/mesa.py) executa os eventos no simulador ou, quando habilitado explicitamente, pelo PyAutoGUI.

## Controle opcional por câmera

Instale os pacotes da câmera e baixe uma vez o modelo Hand Landmarker do MediaPipe. O aplicativo lê o arquivo local `modelos/mao.task`. Troque `--camera 0` se o dispositivo desejado usar outro índice.

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-camera.txt
New-Item -ItemType Directory -Path modelos -Force | Out-Null
Invoke-WebRequest -Uri 'https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task' -OutFile 'modelos/mao.task'
.\.venv\Scripts\python.exe -m air_mouse calibrar --camera 0 --mao direita
.\.venv\Scripts\python.exe -m air_mouse camera --camera 0 --ganho 1 --suavizacao 0.4
```

Aponte para os quatro cantos na ordem indicada. Em cada canto, espere **10/10** leituras e pressione Espaço. A calibração salva a mão e os limites de movimento em `local/calibracao.json`. Pressione Esc com a janela em foco para sair.

Use `--mao esquerda` na calibração para a mão esquerda. Aumente `--ganho` para ampliar o alcance. Em `--suavizacao`, valores mais próximos de 1 acompanham movimentos rápidos. Comece pelo simulador. Para controlar o monitor principal, acrescente `--controlar-sistema` ao comando de câmera e confirme na janela. Mantenha o punho fechado para iniciar. Repita para pausar ou clique em **Pausar**.

## Validação e limites

Os [testes](tests/test_mesa.py) cobrem a reprodução, perda da mão durante o arrasto, ruído na pinça e calibração inválida. Acrescente `--midia --sem-janela` a `demo` para recriar as duas imagens do README. Rastreamento físico e comandos do sistema precisam de validação separada na máquina de uso. Iluminação, enquadramento e resolução da câmera afetam o resultado.

---

[**Desenvolvedor Christian Sousa**](https://christiansousa.dev)
