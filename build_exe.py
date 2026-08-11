"""
Script utilitário para compilar o projeto em um executável (.exe) standalone
usando PyInstaller.
"""

import os
import subprocess
import sys


def build():
    print("=" * 60)
    print("🔨 Iniciando processo de compilação com PyInstaller...")
    print("=" * 60)

    base_dir = os.path.dirname(os.path.abspath(__file__))
    icon_path = os.path.join(base_dir, "assets", "icon.ico")
    assets_dir = os.path.join(base_dir, "assets")

    # Comando PyInstaller
    # --noconsole: não abre janela preta de terminal do DOS ao abrir o app
    # --onefile: empacota tudo em um único arquivo .exe independente
    # --collect-all customtkinter: garante que fontes, temas e json do CustomTkinter sejam incluídos
    # --icon: define o ícone do arquivo .exe
    # --add-data: inclui pasta de assets com ícones
    # --name: define o nome do executável gerado
    cmd = [
        sys.executable,
        "-m",
        "PyInstaller",
        "--noconsole",
        "--onefile",
        "--collect-all",
        "customtkinter",
        f"--add-data={assets_dir};assets",
        "--name",
        "PyToolbox",
    ]

    if os.path.exists(icon_path):
        cmd.append(f"--icon={icon_path}")

    cmd.append("main.py")

    print(f"Executando: {' '.join(cmd)}\n")
    result = subprocess.run(cmd)

    if result.returncode == 0:
        dist_path = os.path.abspath(os.path.join("dist", "PyToolbox.exe"))
        print("\n" + "=" * 60)
        print("🎉 Compilação concluída com SUCESSO!")
        print(f"📁 O executável está pronto em:\n   {dist_path}")
        print("=" * 60)
    else:
        print("\n❌ Ocorreu um erro durante a compilação.")


if __name__ == "__main__":
    build()
