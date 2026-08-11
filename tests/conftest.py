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
def sample_image_png(tmp_path):
    """Cria uma imagem PNG válida (100x100 RGB) para testes."""
    from PIL import Image

    img_path = str(tmp_path / "sample.png")
    img = Image.new("RGBA", (100, 100), color=(255, 0, 0, 255))
    img.save(img_path, format="PNG")
    return img_path


@pytest.fixture
def sample_image_jpg(tmp_path):
    """Cria uma segunda imagem JPEG válida (120x80 RGB) para testes."""
    from PIL import Image

    img_path = str(tmp_path / "sample2.jpg")
    img = Image.new("RGB", (120, 80), color=(0, 255, 0))
    img.save(img_path, format="JPEG")
    return img_path


@pytest.fixture
def log_collector():
    """Captura logs emitidos pelos serviços durante os testes."""
    logs = []

    def callback(message: str):
        logs.append(message)

    callback.logs = logs  # type: ignore
    return callback
