import customtkinter as ctk

from gui.app import App


def main():
    # Configuração global de tema do CustomTkinter
    ctk.set_appearance_mode("Dark")  # Opções: "Dark", "Light", "System"
    ctk.set_default_color_theme("blue")  # Opções: "blue", "dark-blue", "green"

    # Inicialização da Janela Principal
    app = App()
    app.mainloop()


if __name__ == "__main__":
    main()
