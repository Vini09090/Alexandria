from pathlib import Path
from PIL import Image
import customtkinter as ctk
from Janelas.tema import (
    definir_tema,
    alternar_tema,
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
from icons.Renderizador import GerenciadorImagem
from Dados.Configurações import Configuracoes


PASTA_ICONS = Path(__file__).resolve().parent.parent / "icons"

ctk.set_default_color_theme("blue")


class TelaConfiguracoes(ctk.CTkToplevel):
    def __init__(self, master=None):
        super().__init__(master)

        self.configuracoes = Configuracoes()

        tema_salvo = obter_tema()
        definir_tema(tema_salvo)

        self.title("Alexandria - Configurações")
        self.geometry("1920x1080")
        self.minsize(1000, 800)
        self.configure(fg_color=COR_FUNDO_PRINCIPAL)

        self.sidebar_aberta = True
        self.sidebar_largura = 190
        self.sidebar_largura_fechada = 65
        self.animando_sidebar = False

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.sidebar = ctk.CTkFrame(
            self,
            width=self.sidebar_largura,
            corner_radius=0,
            fg_color=COR_FUNDO_PRINCIPAL
        )
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar.grid_propagate(False)
        self.sidebar.pack_propagate(False)

        self.conteudo = ctk.CTkFrame(
            self,
            corner_radius=0,
            fg_color=COR_FUNDO_PRINCIPAL
        )
        self.conteudo.grid(row=0, column=1, sticky="nsew")
        self.conteudo.grid_rowconfigure(0, weight=1)
        self.conteudo.grid_columnconfigure(0, weight=1)

        self.criar_sidebar()
        self.criar_conteudo()
        self.mostrar_aparencia()

    def criar_sidebar(self):
        self.botao_menu = ctk.CTkButton(
            self.sidebar,
            text="☰",
            width=45,
            height=40,
            fg_color="transparent",
            hover_color=COR_CARTOES,
            font=ctk.CTkFont(size=24),
            text_color=COR_TEXTO_PRINCIPAL,
            command=self.alternar_sidebar
        )
        self.botao_menu.pack(
            anchor="w",
            padx=12,
            pady=(15, 20)
        )

        self.botao_aparencia = self.criar_item(
            "◐",
            "Aparência",
            self.mostrar_aparencia
        )

        self.botao_categorias = self.criar_item(
            "▤",
            "Categorias",
            self.mostrar_categorias
        )

        self.botao_informacoes = self.criar_item(
            "ⓘ",
            "Informações",
            self.mostrar_informacoes
        )

        self.botao_voltar = ctk.CTkButton(
            self.sidebar,
            text="",
            anchor="w",
            height=35,
            fg_color="transparent",
            hover_color=COR_CARTOES,
            text_color=COR_TEXTO_PRINCIPAL,
            font=ctk.CTkFont(size=12),
            command=self.voltar,
            image=GerenciadorImagem.Criar_icone(
                PASTA_ICONS / "voltar.png"
            )
        )
        self.botao_voltar.pack(
            side="bottom",
            fill="x",
            padx=10,
            pady=15
        )

    def criar_item(self, icone, texto, comando):
        botao = ctk.CTkButton(
            self.sidebar,
            text=f"{icone}   {texto}",
            anchor="w",
            height=44,
            corner_radius=7,
            fg_color="transparent",
            hover_color=COR_HOVER,
            text_color=COR_TEXTO_PRINCIPAL,
            font=ctk.CTkFont(size=14),
            command=comando
        )
        botao.pack(
            fill="x",
            padx=8,
            pady=3
        )
        return botao

    def voltar(self):
        self.master.deiconify()
        self.destroy()

    def criar_conteudo(self):
        self.area = ctk.CTkFrame(
            self.conteudo,
            fg_color="transparent"
        )
        self.area.grid(
            row=0,
            column=0,
            sticky="nsew",
            padx=35,
            pady=28
        )
        self.area.grid_columnconfigure(0, weight=1)
        self.area.grid_rowconfigure(2, weight=1)

    def limpar_area(self):
        for widget in self.area.winfo_children():
            widget.destroy()

    def mostrar_aparencia(self):
        self.limpar_area()
        self.selecionar_item(self.botao_aparencia)

        ctk.CTkLabel(
            self.area,
            text="Aparência",
            font=ctk.CTkFont(size=28, weight="bold"),
            text_color=COR_TEXTO_PRINCIPAL
        ).grid(
            row=0,
            column=0,
            sticky="w",
            pady=(5, 8)
        )

        ctk.CTkLabel(
            self.area,
            text="Personalize a aparência do Alexandria.",
            font=ctk.CTkFont(size=14),
            text_color=COR_TEXTO_SECUNDARIO
        ).grid(
            row=1,
            column=0,
            sticky="w",
            pady=(0, 25)
        )

        cartao = ctk.CTkFrame(
            self.area,
            corner_radius=12,
            fg_color=COR_CARTOES,
            border_width=1,
            border_color=COR_BORDAS
        )
        cartao.grid(
            row=2,
            column=0,
            sticky="ew",
            pady=8
        )
        cartao.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            cartao,
            text="Tema",
            font=ctk.CTkFont(size=16, weight="bold"),
            text_color=COR_TEXTO_PRINCIPAL
        ).grid(
            row=0,
            column=0,
            sticky="w",
            padx=20,
            pady=(18, 3)
        )

        self.label_tema = ctk.CTkLabel(
            cartao,
            text=self.texto_tema(),
            text_color=COR_TEXTO_SECUNDARIO
        )
        self.label_tema.grid(
            row=1,
            column=0,
            sticky="w",
            padx=20,
            pady=(0, 18)
        )

        self.botao_tema = ctk.CTkButton(
            cartao,
            text=self.texto_botao_tema(),
            width=150,
            height=38,
            corner_radius=8,
            fg_color=COR_DESTAQUE,
            hover_color=COR_HOVER,
            text_color=COR_TEXTO_PRINCIPAL,
            command=self.mudar_tema
        )
        self.botao_tema.grid(
            row=0,
            column=1,
            rowspan=2,
            padx=20
        )

    def mostrar_categorias(self):
        self.limpar_area()
        self.selecionar_item(self.botao_categorias)

        ctk.CTkLabel(
            self.area,
            text="Categorias",
            font=ctk.CTkFont(size=28, weight="bold"),
            text_color=COR_TEXTO_PRINCIPAL
        ).grid(
            row=0,
            column=0,
            sticky="w",
            pady=(5, 8)
        )

        ctk.CTkLabel(
            self.area,
            text="Organize as categorias utilizadas pelo Alexandria.",
            font=ctk.CTkFont(size=14),
            text_color=COR_TEXTO_SECUNDARIO
        ).grid(
            row=1,
            column=0,
            sticky="w",
            pady=(0, 20)
        )

        cartao = ctk.CTkFrame(
            self.area,
            corner_radius=12,
            fg_color=COR_CARTOES,
            border_width=1,
            border_color=COR_BORDAS
        )
        cartao.grid(
            row=2,
            column=0,
            sticky="nsew",
            pady=8
        )

        self.area.grid_rowconfigure(2, weight=1)
        cartao.grid_columnconfigure(0, weight=1)
        cartao.grid_rowconfigure(1, weight=1)

        ctk.CTkLabel(
            cartao,
            text="Categorias disponíveis",
            font=ctk.CTkFont(size=16, weight="bold"),
            text_color=COR_TEXTO_PRINCIPAL
        ).grid(
            row=0,
            column=0,
            sticky="w",
            padx=20,
            pady=(18, 10)
        )

        self.lista_categorias = ctk.CTkScrollableFrame(
            cartao,
            fg_color="transparent"
        )
        self.lista_categorias.grid(
            row=1,
            column=0,
            sticky="nsew",
            padx=12,
            pady=(0, 10)
        )

        barra = ctk.CTkFrame(
            cartao,
            fg_color="transparent"
        )
        barra.grid(
            row=2,
            column=0,
            sticky="ew",
            padx=15,
            pady=(5, 15)
        )
        barra.grid_columnconfigure(0, weight=1)

        self.entrada_categoria = ctk.CTkEntry(
            barra,
            height=38,
            placeholder_text="Nova categoria",
            placeholder_text_color=COR_TEXTO_SECUNDARIO,
            fg_color=COR_FUNDO_SECUNDARIO,
            border_color=COR_BORDAS,
            border_width=1,
            text_color=COR_TEXTO_PRINCIPAL
        )
        self.entrada_categoria.grid(
            row=0,
            column=0,
            sticky="ew",
            padx=(0, 8)
        )

        ctk.CTkButton(
            barra,
            text="Adicionar",
            width=110,
            height=38,
            fg_color=COR_DESTAQUE,
            hover_color=COR_HOVER,
            text_color=COR_TEXTO_PRINCIPAL,
            command=self.adicionar_categoria
        ).grid(
            row=0,
            column=1
        )

        self.atualizar_lista_categorias()

    def atualizar_lista_categorias(self):
        for widget in self.lista_categorias.winfo_children():
            widget.destroy()

        categorias = self.configuracoes.obter_categorias()

        for indice, categoria in enumerate(categorias):
            linha = ctk.CTkFrame(
                self.lista_categorias,
                corner_radius=8,
                fg_color=COR_FUNDO_SECUNDARIO,
                border_width=1,
                border_color=COR_BORDAS
            )
            linha.pack(
                fill="x",
                pady=3
            )

            ctk.CTkLabel(
                linha,
                text=categoria,
                anchor="w",
                font=ctk.CTkFont(size=14),
                text_color=COR_TEXTO_PRINCIPAL
            ).pack(
                side="left",
                fill="x",
                expand=True,
                padx=12,
                pady=8
            )

            ctk.CTkButton(
                linha,
                text="Remover",
                width=85,
                height=30,
                fg_color="#D93838",
                hover_color="#FF4D4D",
                text_color=COR_TEXTO_PRINCIPAL,
                command=lambda nome=categoria: self.remover_categoria(nome)
            ).pack(
                side="right",
                padx=8
            )

    def adicionar_categoria(self):
        categoria = self.entrada_categoria.get().strip()

        if not categoria:
            return

        if categoria not in self.configuracoes.obter_categorias():
            self.configuracoes.adicionar_categoria(categoria)

        self.entrada_categoria.delete(0, "end")
        self.atualizar_lista_categorias()

    def remover_categoria(self, categoria):
        self.configuracoes.remover_categoria(categoria)
        self.atualizar_lista_categorias()

    def mostrar_informacoes(self):
        self.limpar_area()
        self.selecionar_item(self.botao_informacoes)

        self.area.grid_columnconfigure(0, weight=1)
        self.area.grid_rowconfigure(0, weight=1)

        caminho_imagem = PASTA_ICONS / "Painel.png"

        if not caminho_imagem.exists():
            ctk.CTkLabel(
                self.area,
                text=(
                    "Imagem de informações não encontrada.\n"
                    f"Coloque o arquivo em: {caminho_imagem}"
                ),
                font=ctk.CTkFont(size=13),
                text_color=COR_TEXTO_SECUNDARIO,
                justify="center",
                wraplength=600
            ).grid(
                row=0,
                column=0,
                sticky="nsew",
                padx=15,
                pady=15
            )
            return

        imagem_original = Image.open(caminho_imagem).convert("RGBA")

        self.area.update_idletasks()
        largura_disponivel = max(1, self.area.winfo_width() - 20)
        altura_disponivel = max(1, self.area.winfo_height() - 20)

        proporcao = min(
            largura_disponivel / imagem_original.width,
            altura_disponivel / imagem_original.height
        )

        tamanho = (
            max(1, int(imagem_original.width * proporcao)),
            max(1, int(imagem_original.height * proporcao))
        )

        self.imagem_informacoes = ctk.CTkImage(
            light_image=imagem_original,
            dark_image=imagem_original,
            size=(800, 500)
        )

        self.label_informacoes = ctk.CTkLabel(
            self.area,
            text="",
            image=self.imagem_informacoes
        )
        self.label_informacoes.grid(
            row=0,
            column=0,
            sticky="nsew",
            padx=5,
            pady=5
        )

    def selecionar_item(self, selecionado):
        for botao in (
            self.botao_aparencia,
            self.botao_categorias,
            self.botao_informacoes
        ):
            botao.configure(
                fg_color=(
                    COR_SELECAO
                    if botao == selecionado
                    else "transparent"
                )
            )

    def texto_tema(self):
        return (
            "Tema atual: Claro"
            if obter_tema() == "Light"
            else "Tema atual: Escuro"
        )

    def texto_botao_tema(self):
        return (
            "☀  Modo Claro"
            if obter_tema() == "Dark"
            else "☾  Modo Escuro"
        )

    def mudar_tema(self):
        alternar_tema()

        tema_atual = obter_tema()
        definir_tema(tema_atual)

        self.label_tema.configure(
            text=self.texto_tema()
        )

        self.botao_tema.configure(
            text=self.texto_botao_tema()
        )

    def alternar_sidebar(self):
        if self.animando_sidebar:
            return

        self.animando_sidebar = True

        if self.sidebar_aberta:
            largura_alvo = self.sidebar_largura_fechada
            self.sidebar_aberta = False

            self.botao_aparencia.configure(
                text="◐",
                anchor="center"
            )
            self.botao_categorias.configure(
                text="▤",
                anchor="center"
            )
            self.botao_informacoes.configure(
                text="ⓘ",
                anchor="center"
            )
            self.botao_voltar.configure(anchor="center")

        else:
            largura_alvo = self.sidebar_largura
            self.sidebar_aberta = True

            self.botao_aparencia.configure(
                text="◐   Aparência",
                anchor="w"
            )
            self.botao_categorias.configure(
                text="▤   Categorias",
                anchor="w"
            )
            self.botao_informacoes.configure(
                text="ⓘ   Informações",
                anchor="w"
            )
            self.botao_voltar.configure(anchor="w")

        self.animar_sidebar(
            self.sidebar.winfo_width(),
            largura_alvo
        )

    def animar_sidebar(self, largura_atual, largura_alvo):
        passo = 15
        diferenca = largura_alvo - largura_atual

        if abs(diferenca) <= passo:
            nova_largura = largura_alvo
        else:
            direcao = 1 if diferenca > 0 else -1
            nova_largura = largura_atual + (direcao * passo)

        self.sidebar.configure(width=nova_largura)

        if nova_largura == largura_alvo:
            self.animando_sidebar = False
            return

        self.after(
            10,
            lambda: self.animar_sidebar(
                nova_largura,
                largura_alvo
            )
        )
