"""pdf2markdown: PDF to Markdown Tool

このツールは、PDFファイルをMarkdown形式に変換します。
テキストと表の再現に特化しています。
"""

import os
import sys
import gc
import time
from pathlib import Path
from typing import List, Dict, Tuple
import fitz  # PyMuPDF
import camelot


class PDFToMarkdownConverter:
    """PDFをMarkdownに変換するクラス"""

    def __init__(self, input_dir: str = "./input_pdf", output_dir: str = "./output_md"):
        """
        初期化

        Args:
            input_dir: 入力PDFディレクトリ
            output_dir: 出力Markdownディレクトリ
        """
        self.input_dir = Path(input_dir)
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)

        # パラメータ設定
        self.line_tolerance = 2.0  # 行判定の許容誤差（ピクセル）
        self.paragraph_spacing = 5.0  # 段落間の最小スペース（ピクセル）

    def scan_pdf_files(self) -> List[Path]:
        """
        入力ディレクトリからPDFファイルをスキャン

        Returns:
            PDFファイルパスのリスト
        """
        if not self.input_dir.exists():
            print(f"警告: 入力ディレクトリが存在しません: {self.input_dir}")
            self.input_dir.mkdir(parents=True, exist_ok=True)
            return []

        pdf_files = list(self.input_dir.glob("*.pdf"))
        print(f"発見されたPDFファイル: {len(pdf_files)}件")
        return pdf_files

    def extract_text_with_coordinates(self, page: fitz.Page) -> List[Dict]:
        """
        ページからテキストを座標付きで抽出

        Args:
            page: PyMuPDFのページオブジェクト

        Returns:
            テキストブロックのリスト（座標、テキスト、フォントサイズ含む）
        """
        blocks = []
        text_dict = page.get_text("dict")
        print(f"{text_dict}")

        for block in text_dict.get("blocks", []):
            # テキストブロックのみ処理（画像は除外）
            if block.get("type") == 0:  # type 0 = テキストブロック
                for line in block.get("lines", []):
                    for span in line.get("spans", []):
                        blocks.append({
                            "text": span.get("text", ""),
                            "x0": span.get("bbox")[0],
                            "y0": span.get("bbox")[1],
                            "x1": span.get("bbox")[2],
                            "y1": span.get("bbox")[3],
                            "font_size": span.get("size", 12),
                            "font_name": span.get("font", ""),
                        })

        return blocks

    def group_into_lines(self, blocks: List[Dict]) -> List[List[Dict]]:
        """
        テキストブロックを行にグルーピング

        Args:
            blocks: テキストブロックのリスト

        Returns:
            行ごとにグルーピングされたブロックのリスト
        """
        if not blocks:
            return []

        # y座標でソート
        sorted_blocks = sorted(blocks, key=lambda b: (b["y0"], b["x0"]))

        lines = []
        current_line = [sorted_blocks[0]]

        for block in sorted_blocks[1:]:
            # 前のブロックとのy座標の差を確認
            prev_block = current_line[-1]
            y_diff = abs(block["y0"] - prev_block["y0"])

            if y_diff <= self.line_tolerance:
                # 同じ行として扱う
                current_line.append(block)
            else:
                # 新しい行を開始
                # 現在の行をx座標でソート
                current_line.sort(key=lambda b: b["x0"])
                lines.append(current_line)
                current_line = [block]

        # 最後の行を追加
        if current_line:
            current_line.sort(key=lambda b: b["x0"])
            lines.append(current_line)

        return lines

    def group_into_paragraphs(self, lines: List[List[Dict]]) -> List[List[List[Dict]]]:
        """
        行を段落にグルーピング

        Args:
            lines: 行のリスト

        Returns:
            段落ごとにグルーピングされた行のリスト
        """
        if not lines:
            return []

        paragraphs = []
        current_paragraph = [lines[0]]

        for i in range(1, len(lines)):
            prev_line = lines[i - 1]
            current_line = lines[i]

            # 前の行の下端と現在の行の上端の距離を計算
            prev_y_bottom = max(b["y1"] for b in prev_line)
            current_y_top = min(b["y0"] for b in current_line)

            spacing = current_y_top - prev_y_bottom

            if spacing > self.paragraph_spacing:
                # 新しい段落を開始
                paragraphs.append(current_paragraph)
                current_paragraph = [current_line]
            else:
                # 同じ段落として扱う
                current_paragraph.append(current_line)

        # 最後の段落を追加
        if current_paragraph:
            paragraphs.append(current_paragraph)

        return paragraphs

    def extract_tables(self, pdf_path: Path, page_num: int) -> List[str]:
        """
        ページから表を抽出してMarkdown形式に変換

        Args:
            pdf_path: PDFファイルパス
            page_num: ページ番号（1始まり）

        Returns:
            Markdown形式の表のリスト
        """
        tables = []

        try:
            # Camelotで表を抽出
            tables_camelot = camelot.read_pdf(
                str(pdf_path),
                pages=str(page_num),
                flavor='lattice'  # 罫線ベースの表抽出
            )

            for table in tables_camelot:
                # DataFrameをMarkdownテーブルに変換
                df = table.df

                # 空の行と列を削除
                df = df.replace('', None).dropna(how='all', axis=0).dropna(how='all', axis=1)

                if not df.empty:
                    # 最初の行を列名（ヘッダー）として設定
                    if len(df) > 0:
                        # 最初の行を列名として使用
                        new_header = df.iloc[0]
                        df = df[1:]  # 最初の行を削除
                        df.columns = new_header  # 列名を設定

                    # Markdownテーブル形式に変換
                    md_table = df.to_markdown(index=False)
                    tables.append(md_table)

            # Camelotの一時ファイルを確実にクリーンアップ
            del tables_camelot
            gc.collect()

        except Exception as e:
            print(f"  警告: 表抽出エラー (ページ {page_num}): {e}")
        finally:
            # ガベージコレクションを実行して一時ファイルをクリーンアップ
            gc.collect()

        return tables

    def convert_to_markdown(self, paragraphs: List[List[List[Dict]]], tables: List[str]) -> str:
        """
        段落と表をMarkdown形式に変換

        Args:
            paragraphs: 段落ごとにグルーピングされた行のリスト
            tables: Markdown形式の表のリスト

        Returns:
            Markdown形式のテキスト
        """
        markdown_lines = []

        for paragraph in paragraphs:
            # 段落内の全テキストを連結
            paragraph_text = ""
            for line in paragraph:
                line_text = " ".join(block["text"] for block in line)
                paragraph_text += line_text + " "

            paragraph_text = paragraph_text.strip()

            if paragraph_text:
                # 見出し判定（フォントサイズが大きい場合）
                first_block = paragraph[0][0]
                font_size = first_block.get("font_size", 12)

                if font_size > 16:
                    markdown_lines.append(f"# {paragraph_text}")
                elif font_size > 14:
                    markdown_lines.append(f"## {paragraph_text}")
                elif font_size > 12:
                    markdown_lines.append(f"### {paragraph_text}")
                else:
                    markdown_lines.append(paragraph_text)

                markdown_lines.append("")  # 段落間の空行

        # 表を追加
        for table in tables:
            markdown_lines.append(table)
            markdown_lines.append("")

        return "\n".join(markdown_lines)

    def convert_pdf(self, pdf_path: Path) -> None:
        """
        1つのPDFファイルをMarkdownに変換

        Args:
            pdf_path: PDFファイルパス
        """
        print(f"\n処理中: {pdf_path.name}")

        doc = None
        try:
            # PDFを開く
            doc = fitz.open(pdf_path)
            all_markdown = []

            # ページごとに処理
            for page_num in range(len(doc)):
                page = doc[page_num]
                print(f"  ページ {page_num + 1}/{len(doc)} を処理中...")

                # テキスト抽出
                blocks = self.extract_text_with_coordinates(page)
                print(f"{blocks}")

                # 行にグルーピング
                lines = self.group_into_lines(blocks)

                # 段落にグルーピング
                paragraphs = self.group_into_paragraphs(lines)

                # 表を抽出
                tables = self.extract_tables(pdf_path, page_num + 1)

                # Markdownに変換
                markdown = self.convert_to_markdown(paragraphs, tables)

                # ページ区切りを追加
                all_markdown.append(f"Page {page_num + 1}\n{markdown}")

                # Windowsでの一時ファイルクリーンアップのため少し待機
                time.sleep(0.1)

            # Markdownファイルとして保存
            output_path = self.output_dir / f"{pdf_path.stem}.md"
            with open(output_path, "w", encoding="utf-8") as f:
                f.write("\n\n".join(all_markdown))

            print(f"  完了: {output_path.name}")

        except Exception as e:
            print(f"  エラー: {pdf_path.name} の変換に失敗しました: {e}")

        finally:
            # PDFドキュメントを確実にクローズ
            if doc is not None:
                doc.close()
            # ガベージコレクションを実行
            gc.collect()

    def run(self) -> None:
        """メイン処理を実行"""
        print("=" * 60)
        print("PDF to Markdown 変換ツール")
        print("=" * 60)

        # PDFファイルをスキャン
        pdf_files = self.scan_pdf_files()

        if not pdf_files:
            print("\n変換するPDFファイルが見つかりませんでした。")
            print(f"PDFファイルを {self.input_dir} に配置してください。")
            return

        # 各PDFを変換
        for pdf_path in pdf_files:
            self.convert_pdf(pdf_path)

        print("\n" + "=" * 60)
        print(f"変換完了: {len(pdf_files)}件のPDFを処理しました")
        print(f"出力先: {self.output_dir}")
        print("=" * 60)


if __name__ == "__main__":
    converter = PDFToMarkdownConverter()
    converter.run()
