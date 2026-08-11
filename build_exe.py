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

    # Comando PyInstaller
    # --noconsole: não abre janela preta de terminal do DOS ao abrir o app
    # --onefile: empacota tudo em um único arquivo .exe independente
    # --collect-all customtkinter: garante que fontes, temas e json do CustomTkinter sejam incluídos
    # --name: define o nome do executável gerado
    cmd = [
        sys.executable,
        "-m",
        "PyInstaller",
        "--noconsole",
        "--onefile",
        "--collect-all",
        "customtkinter",
        "--name",
        "PyToolbox",
        "main.py",
    ]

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
