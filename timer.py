
import time
import random
import shutil
import subprocess
import sys
import re
import os
import tkinter as tk
import pathlib

tempo_padrao = "10s"
tamanho_maximo = 300
tempo_de_tela = 3
margem = 20

packed = getattr(sys, "frozen", False)
pasta = pathlib.Path(sys.executable if getattr(sys, "frozen", False) else __file__).resolve().parent
pasta_audios = pasta  / "audios"
pasta_imagem = pasta / "imagem"

def ler_tempo(texto):
    texto = texto.lower().strip()
    if texto.isdigit():
        texto += "m"
    m = re.fullmatch(r"(?:(\d+)h)?(?:(\d+)m)?(?:(\d+)s)?", texto)
    if not texto or not m:
        sys.exit(f"tempo invalido: {texto!r}. exemplos: 1h30m, 25m, 10s")
    h, mi, s = (int(v or 0) for v in m.groups())
    return h * 3600 + mi * 60 + s

def play(som):
    player = [
        ["ffplay", "-nodisp", "-autoexit", "-loglevel", "quiet"],
        ["mpv", "--no-video", "--really-quiet"],
        ["paplay"], #pulseplay
        ["pw-play"], #pipewire
    ]
    for comandos in player:
        if shutil.which(comandos[0]):
            return subprocess.Popen(comandos + [str(som)])
    print("nenhum player encontrado, instale ffmpeg.")
    return None

def sorte(pasta, extensoes):
    pasta.mkdir(exist_ok=True)
    arquivos = [a for a in pasta.iterdir() if a.suffix.lower() in extensoes]
    return random.choice(arquivos) if arquivos else None

def carrega_imagem(caminho):
    try:
        from PIL import Image, ImageTk
    except ImportError:
        img = tk.PhotoImage(file=str(caminho))
        maximo = max(img.width(), img.height())
        fator = -(-maximo // tamanho_maximo)
        return img.subsample(fator) if fator > 1 else img
    img = Image.open(caminho)
    img.thumbnail((tamanho_maximo, tamanho_maximo))
    return ImageTk.PhotoImage(img)

def alerta():
    som = sorte(pasta_audios, {".mp3", ".wav", ".ogg", ".flac"})
    imagem = sorte(pasta_imagem, {".png", ".gif", ".jpg", ".jpeg"})

    processo  = play(som) if som else None
    if not som:
        print(f"coloque audios na pasta {pasta_audios}")
    if not imagem:
        print(f"coloque a imagem na pasta {pasta_imagem}")
        if processo:
                processo.wait()
        return

    janela = tk.Tk()
    janela.withdraw()
    janela.overrideredirect(True)
    foto = carrega_imagem(imagem)
    tk.Label(janela, image=foto, borderwidth=0).pack()

    x = janela.winfo_screenwidth() - foto.width() - margem
    y = janela.winfo_screenheight() - foto.height() - margem * 3
    janela.geometry(f"+{x}+{y}")
    janela.deiconify()
    janela.attributes("-topmost", True)

    inicio = time.time()

    def verify():
        running = processo is not None and processo.poll() is None
        if running or time.time() - inicio < tempo_de_tela:
            janela.after (200, verify)
        else:
            janela.destroy()
    def close():
        if processo and processo.poll() is None:
            processo.terminate()
            janela.destroy()

    janela.bind("<Button-1>", close)
    verify()
    janela.mainloop()

def main():
    segundos = ler_tempo(sys.argv[1] if len(sys.argv) > 1 else tempo_padrao)
    fim = time.monotonic() + segundos
    try:
        while (resta := fim - time.monotonic()) > 0:
            h, r = divmod(int(resta + 0.999), 3600)
            m, s = divmod(r, 60)
            print(f"\r{h:02}:{m:02}:{s:02}", end="", flush=True)
            time.sleep(min(resta, 0.2))
        print("\resgotado")
        alerta()
    except KeyboardInterrupt:
        print("\ncancelado")


if __name__ == "__main__":
    main()