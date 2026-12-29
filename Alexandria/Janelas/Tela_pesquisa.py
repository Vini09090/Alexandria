import subprocess
import threading
from pathlib import Path
import customtkinter as ctk
from Dados.sistema_pesquisa import Pesquisa
from Janelas.TelaExibição import Tela_exibição
from icons.Renderizador import GerenciadorImagem
from Janelas.tema import (
    definir_tema,
    obter_tema,
    COR_FUNDO_PRINCIPAL,
    COR_FUNDO_SECUNDARIO,
    COR_CARTOES,
    COR_DESTAQUE,
    COR_HOVER,
    COR_TEXTO_PRINCIPAL,
    COR_TEXTO_SECUNDARIO,
    COR_BORDAS,
    COR_SELECAO
)


# Diretório dos ícones do projeto.
PASTA_ICONS = Path(__file__).resolve().parent.parent / "icons"

# Extensões consideradas como livros/documentos da biblioteca.
EXTENSOES_LIVROS = {
    ".pdf",
    ".epub",
    ".txt",
    ".doc",
    ".docx",
}

# Ícones usados nas categorias encontradas em ~/Biblioteca.
ICONES_CATEGORIAS = {
    "Todos": "📚",
    "Romance": "❤️",
    "Matemática": "📐",
    "Ciências": "🔬",
    "Computação": "💻",
    "Literatura": "📖",
    "História": "🏛️",
    "Filosofia": "🧠",
    "Artes": "🎨",
}
ctk.set_default_color_theme("blue")


class TelaPesquisa(ctk.CTkToplevel):
    def __init__(self, master=None):
        super().__init__(master)

        definir_tema(obter_tema())

        self.geometry("1920x1080")
        self.minsize(1000, 750)
        self.title("Alexandria - Pesquisar Livros")
        self.configure(fg_color=COR_FUNDO_PRINCIPAL)

        self.pesquisa = Pesquisa()
        self.pasta_biblioteca = Path.home() / "Biblioteca"

        self.sidebar_aberta = True
        self.sidebar_largura_aberta = 200
        self.sidebar_largura_fechada = 60
        self.animando = False
        self.passo_animacao = 12

        self.categoria_selecionada = "Todos"
        self.pastas_categorias = {}
        self.botoes_categorias = {}
        self.termo_local = ""

        self.categorias = self.descobrir_categorias()

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.sidebar = ctk.CTkFrame(
            self,
            width=self.sidebar_largura_aberta,
            corner_radius=0,
            fg_color=COR_FUNDO_PRINCIPAL
        )
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar.grid_propagate(False)

        self.conteudo = ctk.CTkFrame(
            self,
            corner_radius=0,
            fg_color=COR_FUNDO_PRINCIPAL
        )
        self.conteudo.grid(row=0, column=1, sticky="nsew")
        self.conteudo.grid_rowconfigure(1, weight=1)
        self.conteudo.grid_columnconfigure(0, weight=1)

        self.criar_sidebar()
        self.criar_conteudo()

    def descobrir_categorias(self):
        categorias = [("📚", "Todos")]
        self.pastas_categorias = {}

        if not self.pasta_biblioteca.is_dir():
            return categorias

        try:
            subpastas = sorted(
                (item for item in self.pasta_biblioteca.iterdir() if item.is_dir()),
                key=lambda item: item.name.casefold()
            )
        except OSError:
            return categorias

        for pasta in subpastas:
            nome = pasta.name
            icone = ICONES_CATEGORIAS.get(nome, "📁")
            categorias.append((icone, nome))
            self.pastas_categorias[nome] = pasta

        return categorias

    def obter_pasta_selecionada(self):
        if self.categoria_selecionada == "Todos":
            return self.pasta_biblioteca

        return self.pastas_categorias.get(self.categoria_selecionada)

    def listar_arquivos(self, pasta, termo=""):
        if pasta is None or not pasta.is_dir():
            return []

        termo = termo.casefold().strip()
        arquivos_encontrados = []

        try:
            for caminho in pasta.rglob("*"):
                try:
                    if not caminho.is_file():
                        continue

                    if caminho.suffix.casefold() not in EXTENSOES_LIVROS:
                        continue

                    if termo and termo not in caminho.stem.casefold():
                        continue

                    arquivos_encontrados.append(caminho)

                except OSError:
                    continue
        except OSError:
            return []

        return sorted(arquivos_encontrados, key=lambda item: item.name.casefold())

    def criar_sidebar(self):
        self.botao_menu = ctk.CTkButton(
            self.sidebar,
            text="☰",
            width=42,
            height=40,
            fg_color="transparent",
            hover_color=COR_CARTOES,
            font=ctk.CTkFont(size=22),
            text_color=COR_TEXTO_PRINCIPAL,
            command=self.alternar_sidebar
        )
        self.botao_menu.pack(anchor="w", padx=9, pady=(12, 10))

        self.titulo_sidebar = ctk.CTkLabel(
            self.sidebar,
            text="CATEGORIAS",
            font=ctk.CTkFont(size=13, weight="bold"),
            text_color=COR_DESTAQUE
        )
        self.titulo_sidebar.pack(anchor="w", padx=15, pady=(0, 10))

        for icone, nome in self.categorias:
            texto_completo = f"{icone}  {nome}"

            botao = ctk.CTkButton(
                self.sidebar,
                text=texto_completo,
                anchor="w",
                height=40,
                corner_radius=7,
                fg_color=(
                    COR_SELECAO
                    if nome == self.categoria_selecionada
                    else "transparent"
                ),
                hover_color=COR_HOVER,
                text_color=COR_TEXTO_PRINCIPAL,
                font=ctk.CTkFont(size=14),
                command=lambda categoria=nome: self.selecionar_categoria(categoria)
            )

            botao.pack(fill="x", padx=6, pady=3)
            botao.icone = icone
            botao.nome = nome
            self.botoes_categorias[nome] = botao

        self.botao_voltar = ctk.CTkButton(
            self.sidebar,
            corner_radius=42,
            text="",
            anchor="w",
            height=39,
            fg_color=COR_DESTAQUE,
            hover_color=COR_HOVER,
            font=ctk.CTkFont(size=14),
            command=self.voltar,
            image=self.carregar_icone("voltar.png")
        )
        
        self.botao_voltar.pack(side="bottom", fill="x", padx=6, pady=15)

    def carregar_icone(self, nome_arquivo):
        caminho = PASTA_ICONS / nome_arquivo

        try:
            if caminho.is_file():
                return GerenciadorImagem.Criar_icone(caminho)
        except (OSError, ValueError, TypeError):
            pass

        return None

    def voltar(self):
        if self.master is not None:
            self.master.deiconify()
        self.destroy()

    def selecionar_categoria(self, categoria):
        self.categoria_selecionada = categoria

        self.label_categoria_atual.configure(
            text=f"Categoria Selecionada: {categoria}"
        )

        for nome, botao in self.botoes_categorias.items():
            botao.configure(
                fg_color=(
                    COR_SELECAO
                    if nome == categoria
                    else "transparent"
                )
            )

        self.atualizar_biblioteca(self.termo_local)

    def alternar_sidebar(self):
        if self.animando:
            return

        self.sidebar_aberta = not self.sidebar_aberta
        self.animando = True

        largura_atual = self.sidebar.winfo_width()

        if self.sidebar_aberta:
            largura_alvo = self.sidebar_largura_aberta
            direcao = 1
        else:
            largura_alvo = self.sidebar_largura_fechada
            direcao = -1

        self.animar_sidebar(largura_atual, largura_alvo, direcao)

    def animar_sidebar(self, largura_atual, largura_alvo, direcao):
        diferenca = largura_alvo - largura_atual

        if abs(diferenca) <= self.passo_animacao:
            nova_largura = largura_alvo
        else:
            nova_largura = largura_atual + (direcao * self.passo_animacao)

        self.sidebar.configure(width=nova_largura)

        if nova_largura <= self.sidebar_largura_fechada + 10:
            self.modo_sidebar_compacto()
        else:
            self.modo_sidebar_expandido()

        if nova_largura == largura_alvo:
            self.animando = False
            return

        self.after(
            15,
            lambda: self.animar_sidebar(
                nova_largura,
                largura_alvo,
                direcao
            )
        )

    def modo_sidebar_compacto(self):
        self.titulo_sidebar.pack_forget()

        for botao in self.botoes_categorias.values():
            botao.configure(text=botao.icone, anchor="center")

        self.botao_voltar.configure(
            text=self.botao_voltar.icone,
            anchor="center"
        )

    def modo_sidebar_expandido(self):
        if not self.titulo_sidebar.winfo_ismapped():
            primeiro_botao = next(iter(self.botoes_categorias.values()), None)

            if primeiro_botao is not None:
                self.titulo_sidebar.pack(
                    anchor="w",
                    padx=15,
                    pady=(0, 10),
                    before=primeiro_botao
                )

        for botao in self.botoes_categorias.values():
            botao.configure(
                text=f"{botao.icone}  {botao.nome}",
                anchor="w"
            )

        self.botao_voltar.configure(
            text=f"{self.botao_voltar.icone}  {self.botao_voltar.nome}",
            anchor="w"
        )

    def criar_conteudo(self):
        self.barra_topo = ctk.CTkFrame(
            self.conteudo,
            height=70,
            corner_radius=0,
            fg_color=COR_FUNDO_PRINCIPAL
        )
        self.barra_topo.grid(row=0, column=0, sticky="ew")
        self.barra_topo.grid_propagate(False)

        self.titulo = ctk.CTkLabel(
            self.barra_topo,
            text="Pesquisar Livros",
            font=ctk.CTkFont(size=22, weight="bold"),
            text_color=COR_TEXTO_PRINCIPAL
        )
        self.titulo.pack(side="left", padx=25)

        self.area = ctk.CTkFrame(
            self.conteudo,
            fg_color="transparent"
        )
        self.area.grid(
            row=1,
            column=0,
            sticky="nsew",
            padx=35,
            pady=40
        )
        self.area.grid_columnconfigure(0, weight=1)
        self.area.grid_rowconfigure(3, weight=1)

        self.label_categoria_atual = ctk.CTkLabel(
            self.area,
            text=f"Categoria Selecionada: {self.categoria_selecionada}",
            font=ctk.CTkFont(size=15, weight="bold"),
            text_color=COR_TEXTO_SECUNDARIO
        )
        self.label_categoria_atual.grid(
            row=0,
            column=0,
            columnspan=2,
            sticky="w",
            pady=(0, 20)
        )

        self.area_pesquisa = ctk.CTkFrame(
            self.area,
            fg_color="transparent"
        )
        self.area_pesquisa.grid(row=1, column=0, sticky="ew")
        self.area_pesquisa.grid_columnconfigure(0, weight=1)

        self.entrada_pesquisa = ctk.CTkEntry(
            self.area_pesquisa,
            height=50,
            corner_radius=15,
            placeholder_text="Digite o nome do livro...",
            placeholder_text_color=COR_TEXTO_SECUNDARIO,
            font=("Arial", 16),
            fg_color=COR_FUNDO_SECUNDARIO,
            border_color=COR_BORDAS,
            border_width=1,
            text_color=COR_TEXTO_PRINCIPAL
        )
        self.entrada_pesquisa.grid(
            row=0,
            column=0,
            sticky="ew",
            padx=(0, 10)
        )

        self.botao_pesquisar = ctk.CTkButton(
            self.area_pesquisa,
            text="",
            width=48,
            height=28,
            corner_radius=20,
            command=self.realizar_pesquisa,
            fg_color=COR_DESTAQUE,
            hover_color=COR_HOVER,
            font=("Arial", 15, "bold"),
            text_color=COR_TEXTO_PRINCIPAL,
            image=self.carregar_icone("search_icon.png")
        )
        self.botao_pesquisar.grid(row=0, column=1)

        self.label_status = ctk.CTkLabel(
            self.area,
            text="",
            text_color=COR_TEXTO_SECUNDARIO,
            font=("Arial", 14)
        )
        self.label_status.grid(
            row=2,
            column=0,
            columnspan=2,
            sticky="w",
            pady=15
        )

        self.entrada_pesquisa.bind(
            "<Return>",
            lambda evento: self.realizar_pesquisa()
        )

        self.criar_biblioteca()

    def criar_biblioteca(self):
        self.frame_biblioteca = ctk.CTkFrame(
            self.area,
            corner_radius=15,
            fg_color=COR_CARTOES,
            border_width=1,
            border_color=COR_BORDAS
        )
        self.frame_biblioteca.grid(
            row=3,
            column=0,
            columnspan=2,
            sticky="nsew",
            pady=(10, 0)
        )
        self.frame_biblioteca.grid_rowconfigure(1, weight=1)
        self.frame_biblioteca.grid_columnconfigure(0, weight=1)

        cabecalho = ctk.CTkFrame(
            self.frame_biblioteca,
            fg_color="transparent"
        )
        cabecalho.grid(row=0, column=0, sticky="ew", padx=20, pady=(15, 5))
        cabecalho.grid_columnconfigure(0, weight=1)

        self.titulo_biblioteca = ctk.CTkLabel(
            cabecalho,
            text="📚 Minha Biblioteca",
            font=ctk.CTkFont(size=18, weight="bold"),
            text_color=COR_TEXTO_PRINCIPAL
        )
        self.titulo_biblioteca.grid(row=0, column=0, sticky="w")

        self.quantidade_livros = ctk.CTkLabel(
            cabecalho,
            text="0 livros",
            text_color=COR_TEXTO_SECUNDARIO,
            font=ctk.CTkFont(size=16)
        )
        self.quantidade_livros.grid(row=0, column=1, sticky="e")

        self.lista_livros = ctk.CTkScrollableFrame(
            self.frame_biblioteca,
            fg_color="transparent"
        )
        self.lista_livros.grid(
            row=1,
            column=0,
            sticky="nsew",
            padx=10,
            pady=(5, 10)
        )

        self.atualizar_biblioteca()

    def atualizar_biblioteca(self, termo=""):
        self.termo_local = termo.strip()

        for widget in self.lista_livros.winfo_children():
            widget.destroy()

        pasta_alvo = self.obter_pasta_selecionada()

        if pasta_alvo is None or not pasta_alvo.is_dir():
            self.quantidade_livros.configure(text="0 livros")
            self.mostrar_mensagem_lista(
                "A pasta da categoria selecionada não foi encontrada."
            )
            return

        livros = self.listar_arquivos(pasta_alvo, self.termo_local)

        self.quantidade_livros.configure(text=f"{len(livros)} livros")

        if not livros:
            if self.termo_local:
                mensagem = "Nenhum arquivo corresponde à pesquisa nesta categoria."
            elif self.categoria_selecionada == "Todos":
                mensagem = "Nenhum livro encontrado na biblioteca."
            else:
                mensagem = "Nenhum livro encontrado nesta categoria."

            self.mostrar_mensagem_lista(mensagem)
            return

        for caminho in livros:
            self.criar_item_livro(caminho)

    def mostrar_mensagem_lista(self, mensagem):
        ctk.CTkLabel(
            self.lista_livros,
            text=mensagem,
            text_color=COR_TEXTO_SECUNDARIO,
            font=("Arial", 14)
        ).pack(pady=30)

    def criar_item_livro(self, caminho):
        caminho = Path(caminho)

        item = ctk.CTkButton(
            self.lista_livros,
            text=f"📖  {caminho.stem}",
            anchor="w",
            height=45,
            corner_radius=8,
            fg_color=COR_FUNDO_SECUNDARIO,
            hover_color=COR_HOVER,
            text_color=COR_TEXTO_PRINCIPAL,
            font=("Arial", 14),
            command=lambda arquivo=caminho: self.abrir_livro(arquivo)
        )
        item.pack(fill="x", padx=5, pady=3)

    def abrir_livro(self, caminho):
        caminho = Path(caminho)

        if not caminho.is_file():
            self.label_status.configure(text="O arquivo não foi encontrado.")
            return

        try:
            subprocess.Popen(["xdg-open", str(caminho)])
        except OSError as erro:
            self.label_status.configure(text=f"Não foi possível abrir o arquivo: {erro}")

    def realizar_pesquisa(self):
        termo = self.entrada_pesquisa.get().strip()
        self.atualizar_biblioteca(termo)

        if not termo:
            self.label_status.configure(
                text="Digite algo para pesquisar."
            )
            return

        self.botao_pesquisar.configure(
            state="disabled",
            text="..."
        )
        self.label_status.configure(text="Pesquisando também nas fontes online...")

        self.janela_resultados = Tela_exibição(master=self)

        threading.Thread(
            target=self.executar_pesquisa,
            args=(termo,),
            daemon=True
        ).start()

    def executar_pesquisa(self, termo):
        try:
            resultados = self.pesquisa.realizar_pesquisa(termo)
            erro = None
        except Exception as excecao:
            resultados = []
            erro = str(excecao)

        self.after(
            0,
            lambda: self.finalizar_pesquisa(resultados, erro)
        )

    def finalizar_pesquisa(self, resultados, erro=None):
        self.botao_pesquisar.configure(
            state="normal",
            text=""
        )

        if erro:
            self.label_status.configure(
                text=f"Erro ao realizar a pesquisa online: {erro}"
            )
            self.janela_resultados.exibir_resultados([])
            return

        if not resultados:
            self.label_status.configure(
                text="Nenhum resultado online encontrado."
            )
            self.janela_resultados.exibir_resultados([])
            return

        self.label_status.configure(
            text=f"{len(resultados)} resultados online encontrados."
        )
        self.janela_resultados.exibir_resultados(resultados)


if __name__ == "__main__":
    app = ctk.CTk()
    app.withdraw()

    definir_tema(obter_tema())

    tela = TelaPesquisa(master=app)
    tela.mainloop()
