import os

from PIL import Image
from pypdf import PdfReader

from core.image_service import ImageService


class TestImageService:
    def test_get_image_info_valid(self, sample_image_png):
        info = ImageService.get_image_info(sample_image_png)
        assert info["width"] == 100
        assert info["height"] == 100
        assert info["format"] == "PNG"
        assert info["mode"] == "RGBA"
        assert info["size_bytes"] > 0
        assert info["error"] is None

    def test_get_image_info_nonexistent(self):
        info = ImageService.get_image_info("nonexistent_img_123.jpg")
        assert info.get("error") is not None

    def test_convert_image_png_to_webp(self, sample_image_png, temp_dir, log_collector):
        service = ImageService(log_callback=log_collector)
        out_folder = os.path.join(temp_dir, "converted")

        target = service.convert_image(
            input_path=sample_image_png,
            output_format="WEBP",
            output_folder=out_folder,
            quality=90,
        )
        assert target is not None
        assert os.path.exists(target)
        assert target.endswith(".webp")

        with Image.open(target) as img:
            assert img.format == "WEBP"

    def test_convert_image_png_to_jpeg_rgb_conversion(
        self, sample_image_png, temp_dir, log_collector
    ):
        service = ImageService(log_callback=log_collector)
        out_folder = os.path.join(temp_dir, "converted_jpg")

        target = service.convert_image(
            input_path=sample_image_png,
            output_format="JPEG",
            output_folder=out_folder,
            quality=85,
        )
        assert target is not None
        assert os.path.exists(target)

        with Image.open(target) as img:
            assert img.format == "JPEG"
            assert img.mode == "RGB"

    def test_convert_image_with_resize_scale(self, sample_image_png, temp_dir, log_collector):
        service = ImageService(log_callback=log_collector)
        out_folder = os.path.join(temp_dir, "resized")

        target = service.convert_image(
            input_path=sample_image_png,
            output_format="PNG",
            output_folder=out_folder,
            resize_scale=0.5,
        )
        assert target is not None
        with Image.open(target) as img:
            assert img.width == 50
            assert img.height == 50

    def test_convert_image_with_custom_dimensions(self, sample_image_png, temp_dir, log_collector):
        service = ImageService(log_callback=log_collector)
        out_folder = os.path.join(temp_dir, "custom_res")

        target = service.convert_image(
            input_path=sample_image_png,
            output_format="PNG",
            output_folder=out_folder,
            custom_width=64,
            custom_height=48,
        )
        assert target is not None
        with Image.open(target) as img:
            assert img.width == 64
            assert img.height == 48

    def test_convert_batch(self, sample_image_png, sample_image_jpg, temp_dir, log_collector):
        service = ImageService(log_callback=log_collector)
        out_folder = os.path.join(temp_dir, "batch_out")

        count = service.convert_batch(
            image_paths=[sample_image_png, sample_image_jpg],
            output_format="WEBP",
            output_folder=out_folder,
            quality=80,
        )
        assert count == 2
        assert os.path.exists(os.path.join(out_folder, "sample.webp"))
        assert os.path.exists(os.path.join(out_folder, "sample2.webp"))

    def test_images_to_pdf_success(
        self, sample_image_png, sample_image_jpg, temp_dir, log_collector
    ):
        service = ImageService(log_callback=log_collector)
        pdf_out = os.path.join(temp_dir, "images_combined.pdf")

        success = service.images_to_pdf([sample_image_png, sample_image_jpg], pdf_out)
        assert success is True
        assert os.path.exists(pdf_out)

        reader = PdfReader(pdf_out)
        assert len(reader.pages) == 2

    def test_images_to_pdf_empty_list(self, temp_dir, log_collector):
        service = ImageService(log_callback=log_collector)
        pdf_out = os.path.join(temp_dir, "empty.pdf")

        success = service.images_to_pdf([], pdf_out)
        assert success is False
