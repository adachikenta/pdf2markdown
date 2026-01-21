"""単体テスト"""
import sys
import os
import pytest

# プロジェクトルートをパスに追加
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from pdf2markdown import PDFToMarkdownConverter


class TestPDFToMarkdownConverter:
    """PDFToMarkdownConverterクラスのテスト"""
    def setup_method(self):
        """各テスト前のセットアップ"""
        self.converter = PDFToMarkdownConverter(
            input_dir="./tests/test_input_pdf",
            output_dir="./tests/test_output_md"
        )

    def teardown_method(self):
        """各テスト後のクリーンアップ"""
        # 出力ディレクトリのファイルを削除
        for file in self.converter.output_dir.glob("*"):
            file.unlink()

    def test_scan_pdf_files_no_directory(self):
        """入力ディレクトリが存在しない場合のテスト"""
        converter = PDFToMarkdownConverter(
            input_dir="./tests/non_existent_dir",
            output_dir="./tests/test_output_md"
        )
        pdf_files = converter.scan_pdf_files()
        assert pdf_files == []
        assert converter.input_dir.exists()

    def test_scan_pdf_files_with_pdfs(self):
        """PDFファイルが存在する場合のスキャンテスト"""
        pdf_files = self.converter.scan_pdf_files()
        assert isinstance(pdf_files, list)
        assert all(file.suffix == ".pdf" for file in pdf_files)
