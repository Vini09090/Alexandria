import customtkinter as ctk
import json
import os
from pathlib import Path

# Paleta de Cores Oficial - Alexandria (Nova Identidade Visual)
COR_FUNDO_PRINCIPAL = "#080F1C"
COR_FUNDO_SECUNDARIO = "#111D32"
COR_CARTOES = "#172640"
COR_DESTAQUE = "#1769FF"
COR_HOVER = "#2585FF"
COR_TEXTO_PRINCIPAL = "#F2F5FA"
COR_TEXTO_SECUNDARIO = "#A4B1C5"
COR_BORDAS = "#263B5A"
COR_SELECAO = "#172640"

# O tema empacotado é somente o valor inicial; a preferência fica no usuário.
TEMA_PADRAO = Path(__file__).resolve().parent / "tema.json"
if os.name == "nt":
    PASTA_CONFIG = Path(os.environ.get("APPDATA") or (Path.home() / "AppData" / "Roaming"))
else:
    PASTA_CONFIG = Path(os.environ.get("XDG_CONFIG_HOME") or (Path.home() / ".config"))
ARQUIVO_TEMA = PASTA_CONFIG / "Alexandria" / "tema.json"

def paleta(nome : str) ->str:
    with open('dados.json', 'r', encoding='utf-8') as arquivo:
        dados = json.load(arquivo)

    return (dados[nome])

def obter_tema():
    try:
        arquivo = ARQUIVO_TEMA if ARQUIVO_TEMA.exists() else TEMA_PADRAO
        if arquivo.exists():
            dados = json.loads(arquivo.read_text(encoding="utf-8"))
            tema = dados.get("tema", "Dark")
            if tema in ("Light", "Dark", "System"):
                return tema
    except Exception:
        pass

    return "Dark"


def definir_tema(tema):
    if tema not in ("Light", "Dark", "System"):
        tema = "Dark"

    ctk.set_appearance_mode(tema)

    try:
        ARQUIVO_TEMA.parent.mkdir(parents=True, exist_ok=True)
        ARQUIVO_TEMA.write_text(
            json.dumps({"tema": tema}, ensure_ascii=False, indent=4),
            encoding="utf-8"
        )
    except Exception:
        pass


def alternar_tema():
    novo_tema = "Light" if obter_tema() == "Dark" else "Dark"
    definir_tema(novo_tema)
    return novo_tema
