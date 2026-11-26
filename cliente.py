import tkinter as tk
from tkinter import messagebox
import requests


class ClienteJogo:
    """Gerencia a comunicação entre a interface e o servidor."""

    def __init__(self, url_servidor):
        self.url_servidor = url_servidor

    def enviar_jogada(self, jogada):
        resposta = requests.post(
            f"{self.url_servidor}/jogar",
            json={"jogada": jogada},
            timeout=3
        )
        resposta.raise_for_status()
        return resposta.json()

    def obter_placar(self):
        resposta = requests.get(f"{self.url_servidor}/placar", timeout=3)
        resposta.raise_for_status()
        return resposta.json()

    def reiniciar_placar(self):
        resposta = requests.post(f"{self.url_servidor}/resetar", timeout=3)
        resposta.raise_for_status()
        return resposta.json()


class AplicacaoJokenpo:
    """Cria e controla a interface gráfica do jogo."""

    EMOJIS = {
        "pedra": "✊",
        "papel": "✋",
        "tesoura": "✌️"
    }

    RESULTADOS = {
        "vitoria": ("🎉 Você venceu!", "green"),
        "derrota": ("O computador venceu!", "red"),
        "empate": ("Empate!", "gray")
    }

    def __init__(self, janela, cliente):
        self.janela = janela
        self.cliente = cliente

        self.janela.title("Pedra, Papel e Tesoura: O Adversário que Aprende")
        self.janela.geometry("460x420")
        self.janela.resizable(False, False)

        self.criar_interface()
        self.carregar_placar_inicial()

    def criar_interface(self):
        tk.Label(
            self.janela,
            text="Pedra, Papel e Tesoura",
            font=("Arial", 18, "bold")
        ).pack(pady=10)

        self.lbl_resultado = tk.Label(
            self.janela, text="Faça sua jogada!", font=("Arial", 14)
        )
        self.lbl_resultado.pack()

        self.lbl_duelo = tk.Label(self.janela, text="", font=("Arial", 20))
        self.lbl_duelo.pack(pady=10)

        self.lbl_dica = tk.Label(
            self.janela, text="", font=("Arial", 10, "italic")
        )
        self.lbl_dica.pack()

        frame_botoes = tk.Frame(self.janela)
        frame_botoes.pack(pady=15)

        for nome in self.EMOJIS:
            tk.Button(
                frame_botoes,
                text=f"{self.EMOJIS[nome]}\n{nome.capitalize()}",
                font=("Arial", 14),
                width=8,
                command=lambda jogada=nome: self.jogar(jogada)
            ).pack(side="left", padx=8)

        self.lbl_placar = tk.Label(
            self.janela, text="", font=("Arial", 11, "bold")
        )
        self.lbl_placar.pack(pady=5)

        self.lbl_historico = tk.Label(self.janela, text="", font=("Arial", 10))
        self.lbl_historico.pack()

        tk.Button(
            self.janela,
            text="Resetar histórico",
            command=self.resetar
        ).pack(pady=10)

    def jogar(self, jogada):
        try:
            dados = self.cliente.enviar_jogada(jogada)
        except requests.exceptions.RequestException:
            messagebox.showerror(
                "Erro", "Não foi possível conectar ao servidor. "
                "Execute primeiro: python servidor.py"
            )
            return

        computador = dados["computador"]
        self.lbl_duelo.config(
            text=f"Você: {self.EMOJIS[jogada]}   x   "
                 f"PC: {self.EMOJIS[computador]}"
        )

        texto, cor = self.RESULTADOS[dados["resultado"]]
        self.lbl_resultado.config(text=texto, fg=cor)

        if dados["previu"]:
            self.lbl_dica.config(text="🧠 O PC tentou antecipar seu padrão!")
        else:
            self.lbl_dica.config(text="🎲 O PC escolheu uma jogada aleatória.")

        self.atualizar_placar(dados["placar"])

    def atualizar_placar(self, placar):
        self.lbl_placar.config(
            text=f"Vitórias: {placar['vitorias']}   "
                 f"Derrotas: {placar['derrotas']}   "
                 f"Empates: {placar['empates']}"
        )

        historico = placar["historico"]
        self.lbl_historico.config(
            text=f"Suas jogadas → ✊ {historico['pedra']}  "
                 f"✋ {historico['papel']}  ✌️ {historico['tesoura']}"
        )

    def resetar(self):
        confirmar = messagebox.askyesno(
            "Resetar histórico", "Deseja apagar todo o histórico?"
        )
        if not confirmar:
            return

        try:
            dados = self.cliente.reiniciar_placar()
            self.atualizar_placar(dados)
            self.lbl_duelo.config(text="")
            self.lbl_resultado.config(text="Faça sua jogada!", fg="black")
            self.lbl_dica.config(text="")
        except requests.exceptions.RequestException:
            messagebox.showerror("Erro", "Não foi possível conectar ao servidor.")

    def carregar_placar_inicial(self):
        try:
            self.atualizar_placar(self.cliente.obter_placar())
        except requests.exceptions.RequestException:
            messagebox.showwarning(
                "Aviso",
                "Servidor desligado! Execute primeiro: python servidor.py"
            )


if __name__ == "__main__":
    cliente = ClienteJogo("http://127.0.0.1:5000")
    janela = tk.Tk()
    aplicacao = AplicacaoJokenpo(janela, cliente)
    janela.mainloop()
