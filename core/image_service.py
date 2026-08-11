import os
from collections.abc import Callable
from pathlib import Path
from typing import Any

from PIL import Image, ImageOps


class ImageService:
    """
    Serviço desacoplado para manipulação, conversão e otimização de imagens:
    - Conversão entre múltiplos formatos (PNG, JPG, WEBP, ICO, BMP, TIFF)
    - Compressão e otimização de peso
    - Redimensionamento proporcional ou por escala
    - União de múltiplas imagens em um documento PDF
    - Inspeção de metadados e dimensões
    """

    SUPPORTED_FORMATS = ["PNG", "JPEG", "WEBP", "ICO", "BMP", "TIFF"]

    def __init__(self, log_callback: Callable[[str], None] | None = None) -> None:
        self.log_callback = log_callback
        # Limite preventivo contra ataques de descompressão massiva (DecompressionBomb)
        Image.MAX_IMAGE_PIXELS = 100_000_000

    def _log(self, message: str) -> None:
        if self.log_callback:
            self.log_callback(message)
        else:
            print(f"[ImageService] {message}")

    @staticmethod
    def _resolve_safe_dir(path_str: str) -> str:
        """Resolve e cria os diretórios necessários de forma segura."""
        out = Path(path_str).resolve()
        out.mkdir(parents=True, exist_ok=True)
        return str(out)

    @staticmethod
    def get_image_info(image_path: str) -> dict[str, Any]:
        """
        Retorna informações e metadados básicos de um arquivo de imagem.

        Args:
            image_path: Caminho da imagem.

        Returns:
            Dicionário com largura, altura, formato, modo de cores e tamanho em bytes.
        """
        if not os.path.exists(image_path):
            return {"error": f"Arquivo não encontrado: {image_path}"}

        try:
            with Image.open(image_path) as img:
                return {
                    "width": img.width,
                    "height": img.height,
                    "format": img.format,
                    "mode": img.mode,
                    "size_bytes": os.path.getsize(image_path),
                    "error": None,
                }
        except Exception as e:
            return {"error": str(e)}

    def convert_image(
        self,
        input_path: str,
        output_format: str,
        output_folder: str,
        quality: int = 85,
        resize_scale: float = 1.0,
        custom_width: int | None = None,
        custom_height: int | None = None,
    ) -> str | None:
        """
        Converte, redimensiona e otimiza uma imagem individual.

        Args:
            input_path: Caminho da imagem de origem.
            output_format: Formato desejado (ex: 'WEBP', 'PNG', 'JPEG', 'ICO').
            output_folder: Pasta de destino.
            quality: Nível de qualidade (1 a 100).
            resize_scale: Escala percentual (ex: 0.5 para 50%, 1.0 para original).
            custom_width: Largura específica em pixels (opcional).
            custom_height: Altura específica em pixels (opcional).

        Returns:
            Caminho do arquivo salvo ou None em caso de falha.
        """
        if not os.path.exists(input_path):
            self._log(f"[ERRO] Arquivo de origem não encontrado: {input_path}")
            return None

        output_format = output_format.upper()
        if output_format == "JPG":
            output_format = "JPEG"

        try:
            safe_out_dir = self._resolve_safe_dir(output_folder)
            base_name = Path(input_path).stem
            ext = output_format.lower()
            if ext == "jpeg":
                ext = "jpg"

            target_filename = f"{base_name}.{ext}"
            target_path = os.path.join(safe_out_dir, target_filename)

            with Image.open(input_path) as img:
                # Corrige orientação EXIF se presente
                img = ImageOps.exif_transpose(img) or img

                # Ajusta tamanho se solicitado
                if custom_width and custom_height:
                    img = img.resize((custom_width, custom_height), Image.Resampling.LANCZOS)
                elif resize_scale != 1.0 and resize_scale > 0:
                    new_w = max(1, int(img.width * resize_scale))
                    new_h = max(1, int(img.height * resize_scale))
                    img = img.resize((new_w, new_h), Image.Resampling.LANCZOS)

                # Ajustes de modo de cor por formato
                save_kwargs: dict[str, Any] = {}
                if output_format == "JPEG":
                    if img.mode in ("RGBA", "LA", "P"):
                        img = img.convert("RGB")
                    save_kwargs["quality"] = quality
                    save_kwargs["optimize"] = True
                elif output_format == "WEBP":
                    save_kwargs["quality"] = quality
                    save_kwargs["method"] = 6
                elif output_format == "PNG":
                    save_kwargs["optimize"] = True
                elif output_format == "ICO":
                    if img.mode != "RGBA":
                        img = img.convert("RGBA")
                    save_kwargs["sizes"] = [
                        (16, 16),
                        (32, 32),
                        (48, 48),
                        (64, 64),
                        (128, 128),
                        (256, 256),
                    ]

                img.save(target_path, format=output_format, **save_kwargs)

            orig_size = os.path.getsize(input_path) / 1024
            new_size = os.path.getsize(target_path) / 1024
            diff_pct = ((new_size - orig_size) / orig_size) * 100 if orig_size > 0 else 0

            self._log(
                f"[CONVERTIDO] {os.path.basename(input_path)} ➔ {target_filename} "
                f"({orig_size:.1f}KB ➔ {new_size:.1f}KB, {diff_pct:+.1f}%)"
            )
            return target_path

        except Exception as e:
            self._log(f"[ERRO] Falha ao converter {os.path.basename(input_path)}: {e}")
            return None

    def convert_batch(
        self,
        image_paths: list[str],
        output_format: str,
        output_folder: str,
        quality: int = 85,
        resize_scale: float = 1.0,
    ) -> int:
        """
        Converte uma lista de imagens em lote.

        Args:
            image_paths: Lista de caminhos de arquivos.
            output_format: Formato desejado.
            output_folder: Pasta de destino.
            quality: Qualidade de compressão.
            resize_scale: Fator de escala.

        Returns:
            Quantidade de imagens convertidas com sucesso.
        """
        if not image_paths:
            self._log("[ERRO] Nenhuma imagem fornecida para o lote.")
            return 0

        self._log(
            f"[INÍCIO] Iniciando conversão de {len(image_paths)} imagens para {output_format}..."
        )
        success_count = 0

        for idx, path in enumerate(image_paths, start=1):
            self._log(f"[PROCESSANDO] ({idx}/{len(image_paths)}) {os.path.basename(path)}")
            res = self.convert_image(
                input_path=path,
                output_format=output_format,
                output_folder=output_folder,
                quality=quality,
                resize_scale=resize_scale,
            )
            if res:
                success_count += 1

        self._log(
            f"[CONCLUÍDO] Conversão em lote finalizada: {success_count}/{len(image_paths)} imagens processadas com sucesso."
        )
        return success_count

    def images_to_pdf(self, image_paths: list[str], output_pdf_path: str) -> bool:
        """
        Une múltiplas imagens em sequência dentro de um único arquivo PDF.

        Args:
            image_paths: Lista ordenada de caminhos de imagem.
            output_pdf_path: Caminho do arquivo PDF resultante.

        Returns:
            True se o PDF foi criado com sucesso, False caso contrário.
        """
        if not image_paths:
            self._log("[ERRO] Selecione ao menos 1 imagem para gerar o PDF.")
            return False

        if not output_pdf_path:
            self._log("[ERRO] Caminho de saída do PDF não informado.")
            return False

        self._log(f"[INFO] Gerando documento PDF com {len(image_paths)} imagem(ns)...")
        rgb_images: list[Image.Image] = []

        try:
            for path in image_paths:
                if not os.path.exists(path):
                    self._log(f"[ERRO] Arquivo não encontrado: {path}")
                    return False
                with Image.open(path) as img:
                    img = ImageOps.exif_transpose(img) or img
                    if img.mode != "RGB":
                        rgb_images.append(img.convert("RGB"))
                    else:
                        rgb_images.append(img.copy())

            if not rgb_images:
                self._log("[ERRO] Nenhuma imagem válida carregada.")
                return False

            first_image = rgb_images[0]
            rest_images = rgb_images[1:] if len(rgb_images) > 1 else []

            safe_out = Path(output_pdf_path).resolve()
            safe_out.parent.mkdir(parents=True, exist_ok=True)

            first_image.save(
                str(safe_out),
                format="PDF",
                save_all=True,
                append_images=rest_images,
                resolution=100.0,
            )

            self._log(f"[CONCLUÍDO] PDF gerado com sucesso salvo em:\n  -> {safe_out}")
            return True

        except Exception as e:
            self._log(f"[ERRO] Falha ao criar PDF a partir das imagens: {e}")
            return False
        finally:
            for img in rgb_images:
                img.close()
