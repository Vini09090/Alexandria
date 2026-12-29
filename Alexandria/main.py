import subprocess
import sys
from pathlib import Path
from Dados.Configurações import Configuracoes

# Instancia as configurações
configuracoes = Configuracoes()

# Diretório base do script atual
BASE_DIR = Path(__file__).resolve().parent

# Define a pasta da biblioteca usando a Home do computador/configurações
PASTA_BIBLIOTECA = configuracoes.obter_pasta_biblioteca()


def iniciar():
    configuracoes.verificar_biblioteca()

    main = BASE_DIR / "Janelas" / "Sistema_Login.py"

    subprocess.run([sys.executable, str(main)])

if __name__ == "__main__":
    iniciar()
