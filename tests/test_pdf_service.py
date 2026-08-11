import os

from pypdf import PdfReader

from core.pdf_service import PdfService


class TestPdfService:
    def test_get_pdf_info_valid(self, sample_pdf):
        info = PdfService.get_pdf_info(sample_pdf)
        assert info["num_pages"] == 5
        assert info["is_encrypted"] is False
        assert info["error"] is None

    def test_get_pdf_info_nonexistent(self):
        info = PdfService.get_pdf_info("nonexistent_file_12345.pdf")
        assert info["num_pages"] == 0
        assert info["error"] is not None

    def test_parse_page_ranges_standard(self):
        # 1-based to 0-based
        result = PdfService._parse_page_ranges("1-3, 5", total_pages=10)
        assert result == [0, 1, 2, 4]

    def test_parse_page_ranges_reversed(self):
        result = PdfService._parse_page_ranges("5-3", total_pages=10)
        assert result == [2, 3, 4]

    def test_parse_page_ranges_out_of_bounds(self):
        result = PdfService._parse_page_ranges("1, 8-15", total_pages=5)
        assert result == [0]

    def test_parse_page_ranges_invalid_input(self):
        result = PdfService._parse_page_ranges("abc, 2, foo-bar, 4", total_pages=5)
        assert result == [1, 3]

    def test_parse_page_ranges_empty(self):
        assert PdfService._parse_page_ranges("", total_pages=5) == []
        assert PdfService._parse_page_ranges("1-3", total_pages=0) == []

    def test_merge_pdfs_success(self, sample_pdf, sample_pdf_two, temp_dir, log_collector):
        service = PdfService(log_callback=log_collector)
        output_path = os.path.join(temp_dir, "merged.pdf")

        success = service.merge_pdfs([sample_pdf, sample_pdf_two], output_path)
        assert success is True
        assert os.path.exists(output_path)

        reader = PdfReader(output_path)
        assert len(reader.pages) == 8  # 5 + 3

    def test_merge_pdfs_insufficient_files(self, sample_pdf, temp_dir, log_collector):
        service = PdfService(log_callback=log_collector)
        output_path = os.path.join(temp_dir, "merged.pdf")

        success = service.merge_pdfs([sample_pdf], output_path)
        assert success is False
        assert any("pelo menos 2 arquivos" in msg for msg in log_collector.logs)

    def test_merge_pdfs_missing_file(self, sample_pdf, temp_dir, log_collector):
        service = PdfService(log_callback=log_collector)
        output_path = os.path.join(temp_dir, "merged.pdf")

        success = service.merge_pdfs([sample_pdf, "non_existent.pdf"], output_path)
        assert success is False

    def test_extract_pages_success(self, sample_pdf, temp_dir, log_collector):
        service = PdfService(log_callback=log_collector)
        output_path = os.path.join(temp_dir, "extracted.pdf")

        success = service.extract_pages(sample_pdf, "1, 3-4", output_path)
        assert success is True
        assert os.path.exists(output_path)

        reader = PdfReader(output_path)
        assert len(reader.pages) == 3  # pages 1, 3, 4

    def test_extract_pages_invalid_range(self, sample_pdf, temp_dir, log_collector):
        service = PdfService(log_callback=log_collector)
        output_path = os.path.join(temp_dir, "extracted.pdf")

        success = service.extract_pages(sample_pdf, "10-20", output_path)
        assert success is False

    def test_protect_and_unlock_pdf(self, sample_pdf, temp_dir, log_collector):
        service = PdfService(log_callback=log_collector)
        protected_path = os.path.join(temp_dir, "protected.pdf")
        unlocked_path = os.path.join(temp_dir, "unlocked.pdf")

        # Proteger com senha
        success = service.protect_pdf(sample_pdf, "secret123", protected_path)
        assert success is True
        assert os.path.exists(protected_path)

        info = PdfService.get_pdf_info(protected_path)
        assert info["is_encrypted"] is True

        # Desbloquear com senha errada
        fail_unlock = service.unlock_pdf(protected_path, "wrong_pass", unlocked_path)
        assert fail_unlock is False

        # Desbloquear com senha correta
        ok_unlock = service.unlock_pdf(protected_path, "secret123", unlocked_path)
        assert ok_unlock is True
        assert os.path.exists(unlocked_path)

        info_unlocked = PdfService.get_pdf_info(unlocked_path)
        assert info_unlocked["is_encrypted"] is False
        assert info_unlocked["num_pages"] == 5

    def test_extract_text_creates_file(self, sample_pdf, temp_dir, log_collector):
        service = PdfService(log_callback=log_collector)
        txt_path = os.path.join(temp_dir, "output.txt")

        success = service.extract_text(sample_pdf, txt_path)
        assert success is True
        assert os.path.exists(txt_path)

    def test_remove_restrictions_unprotected(self, sample_pdf, temp_dir, log_collector):
        service = PdfService(log_callback=log_collector)
        out_path = os.path.join(temp_dir, "unrestricted.pdf")

        success = service.remove_restrictions(sample_pdf, out_path)
        assert success is True
        assert os.path.exists(out_path)

    def test_recover_pdf_password_numeric(self, sample_pdf, temp_dir, log_collector):
        service = PdfService(log_callback=log_collector)
        protected_path = os.path.join(temp_dir, "locked_pin.pdf")
        recov_out = os.path.join(temp_dir, "recovered.pdf")

        # Proteger com PIN de 4 dígitos
        service.protect_pdf(sample_pdf, "0429", protected_path)

        # Recuperar via modo numeric_4
        success, found_pwd = service.recover_pdf_password(
            pdf_path=protected_path, output_path=recov_out, mode="numeric_4"
        )
        assert success is True
        assert found_pwd == "0429"
        assert os.path.exists(recov_out)

    def test_recover_pdf_password_custom_wordlist(self, sample_pdf, temp_dir, log_collector):
        service = PdfService(log_callback=log_collector)
        protected_path = os.path.join(temp_dir, "locked_word.pdf")
        recov_out = os.path.join(temp_dir, "recovered_word.pdf")

        service.protect_pdf(sample_pdf, "supersegredo", protected_path)

        # Wordlist contendo a senha
        wordlist = ["senha1", "teste", "supersegredo", "admin123"]
        success, found_pwd = service.recover_pdf_password(
            pdf_path=protected_path,
            output_path=recov_out,
            mode="wordlist",
            custom_wordlist=wordlist,
        )
        assert success is True
        assert found_pwd == "supersegredo"
        assert os.path.exists(recov_out)

    def test_render_pdf_page_thumbnail_success(self, sample_pdf):
        img = PdfService.render_pdf_page_thumbnail(sample_pdf, page_index=0, target_height=100)
        assert img is not None
        assert img.height == 100

    def test_render_pdf_page_thumbnail_nonexistent(self):
        img = PdfService.render_pdf_page_thumbnail("nonexistent_file_xyz.pdf")
        assert img is None

    def test_render_merged_preview(self, sample_pdf, sample_pdf_two):
        service = PdfService()
        items = service.render_merged_preview([sample_pdf, sample_pdf_two], max_pages_per_doc=2)
        assert len(items) == 4  # 2 pages from sample_pdf + 2 pages from sample_pdf_two
        assert items[0]["page_num"] == 1
        assert items[0]["image"] is not None

    def test_render_extracted_preview(self, sample_pdf):
        service = PdfService()
        items = service.render_extracted_preview(sample_pdf, page_ranges="1, 3-4")
        assert len(items) == 3
        assert items[0]["page_num"] == 1
        assert items[1]["page_num"] == 3
        assert items[2]["page_num"] == 4

    def test_render_document_preview_with_rotation(self, sample_pdf):
        service = PdfService()
        items = service.render_document_preview(sample_pdf, max_pages=3, rotation=90)
        assert len(items) == 3
        assert items[0]["image"] is not None

    def test_render_remove_pages_preview(self, sample_pdf):
        service = PdfService()
        items = service.render_remove_pages_preview(sample_pdf, pages_to_remove="2, 4")
        # 5 pages total - 2 removed = 3 pages (pages 1, 3, 5)
        assert len(items) == 3
        assert items[0]["page_num"] == 1
        assert items[1]["page_num"] == 3
        assert items[2]["page_num"] == 5

    def test_rotate_pages(self, sample_pdf, temp_dir):
        service = PdfService()
        out_path = os.path.join(temp_dir, "rotated.pdf")
        success = service.rotate_pages(
            sample_pdf, rotation=90, page_ranges="1-2", output_path=out_path
        )
        assert success is True
        assert os.path.exists(out_path)
        reader = PdfReader(out_path)
        assert len(reader.pages) == 5
        assert reader.pages[0].rotation == 90
        assert reader.pages[2].rotation == 0

    def test_remove_pages(self, sample_pdf, temp_dir):
        service = PdfService()
        out_path = os.path.join(temp_dir, "removed.pdf")
        success = service.remove_pages(sample_pdf, page_ranges="2, 4", output_path=out_path)
        assert success is True
        assert os.path.exists(out_path)
        reader = PdfReader(out_path)
        assert len(reader.pages) == 3  # 5 - 2 = 3

    def test_split_pdf(self, sample_pdf, temp_dir):
        service = PdfService()
        split_dir = os.path.join(temp_dir, "split_out")
        success = service.split_pdf(sample_pdf, output_folder=split_dir, prefix="doc")
        assert success is True
        files = [f for f in os.listdir(split_dir) if f.endswith(".pdf")]
        assert len(files) == 5

    def test_pdf_to_images(self, sample_pdf, temp_dir):
        service = PdfService()
        img_dir = os.path.join(temp_dir, "img_out")
        saved = service.pdf_to_images(sample_pdf, output_folder=img_dir, image_format="PNG")
        assert len(saved) == 5
        for p in saved:
            assert os.path.exists(p)
            assert p.endswith(".png")

    def test_compress_pdf(self, sample_pdf, temp_dir):
        service = PdfService()
        out_path = os.path.join(temp_dir, "compressed.pdf")
        success = service.compress_pdf(sample_pdf, out_path)
        assert success is True
        assert os.path.exists(out_path)

    def test_add_watermark(self, sample_pdf, temp_dir):
        service = PdfService()
        out_path = os.path.join(temp_dir, "watermarked.pdf")
        success = service.add_watermark(sample_pdf, "CONFIDENCIAL", out_path)
        assert success is True
        assert os.path.exists(out_path)
        reader = PdfReader(out_path)
        assert len(reader.pages) == 5

    def test_add_page_numbers(self, sample_pdf, temp_dir):
        service = PdfService()
        out_path = os.path.join(temp_dir, "numbered.pdf")
        success = service.add_page_numbers(sample_pdf, out_path, position="bottom-center")
        assert success is True
        assert os.path.exists(out_path)
        reader = PdfReader(out_path)
        assert len(reader.pages) == 5
