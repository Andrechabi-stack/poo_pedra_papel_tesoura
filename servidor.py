from flask import Flask, request, jsonify
import random
import json
import os


class GerenciadorDados:
    """Responsável por carregar, salvar e reiniciar os dados do jogo."""

    def __init__(self, arquivo="dados.json"):
        self.arquivo = arquivo

    def novo_placar(self):
        return {
            "historico": {"pedra": 0, "papel": 0, "tesoura": 0},
            "vitorias": 0,
            "derrotas": 0,
            "empates": 0
        }

    def carregar(self):
        if os.path.exists(self.arquivo):
            try:
                with open(self.arquivo, "r", encoding="utf-8") as arquivo:
                    return json.load(arquivo)
            except (json.JSONDecodeError, OSError):
                # Se o arquivo estiver inválido, inicia um placar novo.
                return self.novo_placar()

        return self.novo_placar()

    def salvar(self, dados):
        with open(self.arquivo, "w", encoding="utf-8") as arquivo:
            json.dump(dados, arquivo, ensure_ascii=False, indent=2)


class JogoPedraPapelTesoura:
    """Contém as regras, a escolha do computador e o placar."""

    JOGADAS = ["pedra", "papel", "tesoura"]

    # Cada chave representa a jogada vencedora e o valor, a que ela vence.
    VENCE = {
        "pedra": "tesoura",
        "tesoura": "papel",
        "papel": "pedra"
    }

    # Mapeamento inverso: informa qual jogada vence cada opção.
    CONTRA = {
        jogada_perdedora: jogada_vencedora
        for jogada_vencedora, jogada_perdedora in VENCE.items()
    }

    def __init__(self, gerenciador):
        self.gerenciador = gerenciador

    def escolher_jogada_computador(self, historico):
        total_jogadas = sum(historico.values())

        # Após pelo menos três jogadas, há 70% de chance de tentar
        # contrariar a jogada mais frequente do jogador.
        if total_jogadas >= 3 and random.random() < 0.7:
            jogada_favorita = max(historico, key=historico.get)
            return self.CONTRA[jogada_favorita], True

        return random.choice(self.JOGADAS), False

    def jogar(self, jogada_jogador):
        if jogada_jogador not in self.JOGADAS:
            return None

        dados = self.gerenciador.carregar()
        jogada_computador, previu = self.escolher_jogada_computador(
            dados["historico"]
        )

        if jogada_jogador == jogada_computador:
            resultado = "empate"
            dados["empates"] += 1
        elif self.VENCE[jogada_jogador] == jogada_computador:
            resultado = "vitoria"
            dados["vitorias"] += 1
        else:
            resultado = "derrota"
            dados["derrotas"] += 1

        dados["historico"][jogada_jogador] += 1
        self.gerenciador.salvar(dados)

        return {
            "computador": jogada_computador,
            "resultado": resultado,
            "previu": previu,
            "placar": dados
        }

    def obter_placar(self):
        return self.gerenciador.carregar()

    def resetar(self):
        dados = self.gerenciador.novo_placar()
        self.gerenciador.salvar(dados)
        return dados


def criar_app():
    """Configura as rotas HTTP que conectam o cliente ao jogo."""

    app = Flask(__name__)
    gerenciador = GerenciadorDados()
    jogo = JogoPedraPapelTesoura(gerenciador)

    @app.route("/jogar", methods=["POST"])
    def rota_jogar():
        requisicao = request.get_json(silent=True) or {}
        jogada = requisicao.get("jogada")

        resultado = jogo.jogar(jogada)
        if resultado is None:
            return jsonify({"erro": "Jogada inválida"}), 400

        return jsonify(resultado)

    @app.route("/placar", methods=["GET"])
    def rota_placar():
        return jsonify(jogo.obter_placar())

    @app.route("/resetar", methods=["POST"])
    def rota_resetar():
        return jsonify(jogo.resetar())

    return app


if __name__ == "__main__":
    aplicacao = criar_app()
    aplicacao.run(host="127.0.0.1", port=5000, debug=False)
