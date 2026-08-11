import os
import pytest
from pypdf import PdfWriter


@pytest.fixture
def temp_dir(tmp_path):
    """Retorna um diretório temporário para testes."""
    return str(tmp_path)


@pytest.fixture
def sample_pdf(tmp_path):
    """Cria um PDF válido de 5 páginas para uso nos testes."""
    pdf_path = str(tmp_path / "sample.pdf")
    writer = PdfWriter()
    for _ in range(5):
        writer.add_blank_page(width=200, height=200)
    with open(pdf_path, "wb") as f:
        writer.write(f)
    return pdf_path


@pytest.fixture
def sample_pdf_two(tmp_path):
    """Cria um segundo PDF válido de 3 páginas."""
    pdf_path = str(tmp_path / "sample2.pdf")
    writer = PdfWriter()
    for _ in range(3):
        writer.add_blank_page(width=200, height=200)
    with open(pdf_path, "wb") as f:
        writer.write(f)
    return pdf_path


@pytest.fixture
def log_collector():
    """Captura logs emitidos pelos serviços durante os testes."""
    logs = []

    def callback(message: str):
        logs.append(message)

    callback.logs = logs  # type: ignore
    return callback
