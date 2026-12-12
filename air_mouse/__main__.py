import argparse
from .arquivos import save_json
from .mesa import Desk
from .calibracao import load_profile, calibrate
from .visual import save_media


def main():
    p = argparse.ArgumentParser(description="AirMouse")
    p.add_argument("modo", choices=["demo", "calibrar", "camera"])
    p.add_argument("--entrada", default="dados/exemplo/mesa.jsonl")
    p.add_argument("--saida", default="saida/mesa.json")
    p.add_argument("--camera", type=int, default=0)
    p.add_argument(
        "--mao", choices=["direita", "esquerda", "qualquer"], default="qualquer"
    )
    p.add_argument("--ganho", type=float, default=1)
    p.add_argument("--suavizacao", type=float, default=0.4)
    p.add_argument("--controlar-sistema", action="store_true")
    p.add_argument("--sem-janela", action="store_true")
    p.add_argument("--midia", action="store_true")
    args = p.parse_args()
    if not (0 < args.suavizacao <= 1 and args.ganho > 0):
        p.error("Ganho positivo e suavização entre 0 (exclusivo) e 1.")
    if args.modo == "demo":
        app = Desk(args.entrada)
        frames = []
        if args.midia:
            for t in [0, 800, 1100, 1550, 1675, 1800, 1950, 2300, 3100]:
                app.advance(t)
                frames.append(app.render())
            save_media(frames, "docs", 6)
        app.advance(float("inf"))
        save_json(args.saida, app.summary())
        save_json("saida/eventos.json", app.log)
        print(app.summary())
        if not args.sem_janela:
            from .janela import display

            display("AirMouse", Desk(args.entrada))
        return
    from .camera import Camera
    from .janela import display

    path = "local/calibracao.json"
    profile = load_profile(path)
    if args.modo == "calibrar":
        calibrate(Camera(args.camera, args.mao), path)
        return
    app = Desk(None, profile, args.ganho, args.suavizacao, args.controlar_sistema)
    display(
        "AirMouse", app, Camera(args.camera, profile["mao"]), args.controlar_sistema
    )


if __name__ == "__main__":
    main()
