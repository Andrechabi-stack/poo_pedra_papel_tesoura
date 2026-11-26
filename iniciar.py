import os
import socket
import subprocess
import sys
import time

PASTA = os.path.dirname(os.path.abspath(__file__))


def esperar_servidor(host="127.0.0.1", porta=5000, tentativas=30):
    """Aguarda o servidor aceitar conexões antes de abrir o cliente."""
    for _ in range(tentativas):
        try:
            with socket.create_connection((host, porta), timeout=0.5):
                return True
        except OSError:
            time.sleep(0.2)
    return False


def main():
    servidor = subprocess.Popen(
        [sys.executable, os.path.join(PASTA, "servidor.py")], cwd=PASTA
    )
    try:
        if not esperar_servidor():
            print("Não foi possível iniciar o servidor.")
            return
        subprocess.run(
            [sys.executable, os.path.join(PASTA, "cliente.py")], cwd=PASTA
        )
    finally:
        servidor.terminate()
        servidor.wait()


if __name__ == "__main__":
    main()
    