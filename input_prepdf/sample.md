# PDF to Markdown Tool (Specialized for Reproducing Text and Tables)

## Overview

This tool is a Python‑based application designed to convert PDF files into Markdown format.

---

## Features

### Input

Place PDF files in the `./input_pdf/` folder.

### Output

Converted Markdown files are saved in the `./output_md/` folder.
The output filename is based on the original PDF filename.

|Input|Output|
|---|---|
|`sample.pdf`|`sample.md`|

### Main Types of Content Contained in PDFs

1. **Text**
   - The characters themselves
   - Positioned with specified font, size, coordinates, color, etc.
   - PDFs do not have concepts such as “paragraphs,” “lists,” or “tables.”
     They are simply collections of text strings placed at coordinates.
     - PDFs do not contain a “list” structure.
       What appears to be a bullet list is usually just characters like “●” or “・” placed as text.
     - PDFs also do not contain a “table” structure.
       What looks like a table is often represented by a combination of:
         - Drawing commands for lines
         - Text‑drawing commands for cell contents
       Extracting tables requires analyzing these elements together.
2. **Images (Image / XObject)**
   - Bitmap images such as JPEG or PNG
   - Embedded in the PDF as “XObjects”
   - Positioned with specified coordinates and size
3. **Shapes / Vector Graphics (Path / Shape)**
   - Lines, rectangles, circles, polygons, etc.
   - Defined as “Paths” in the PDF
   - Drawn with specified line width, color, fill, etc.
4. **Links (Annotation / Link)**
   - Links to URLs
   - Defined as “Annotations” in the PDF
   - Includes links to other locations within the same page
   - Comments and pop‑ups also fall into this category
5. **Form Fields**
   - Text input fields
   - Checkboxes
   - Dropdowns
   - Digital signature fields
6. **Metadata**
   - Title, author, keywords
   - Creation date of the PDF, etc.

Summary: A PDF is composed of the following objects:

- Page
- Content Stream (drawing commands)
- Font
- XObject (images, etc.)
- Annotation
- Outline (bookmarks)
- Metadata
- Form

---

## Processing Specifications

This section explains how the tool interprets PDF content.
For each type of object, it defines how the content is analyzed and converted into Markdown.
The focus is on text content and its positional information, with special emphasis on reconstructing tables in Markdown.

- **Page**
  - Content is divided by page and treated as Markdown sections.
- **Content Stream**
  - Text‑drawing commands are analyzed to extract text content.

---

## Processing Flow

The overall program workflow is as follows:

1. Scan the `./input_pdf/` folder for PDF files.
2. For each PDF file, perform the following steps:
   - Load the PDF page by page.
     Since each page has its own drawing commands, page‑based processing is fundamental.
   - Extract text elements and retain positional information (coordinates).
     To reconstruct paragraphs, headings, and lists in Markdown, it is essential to obtain text **with coordinates**, not just plain text.
     Information to extract:
     - Text string
     - x and y coordinates (required for paragraph detection)
     - Line height
   - Group text into **lines**.
     PDFs often place words separately, so coordinates are used to combine them into lines.
     Line detection criteria:
     - y‑coordinate differences within a threshold
     - Sort by increasing x‑coordinate
   - Group lines into **paragraphs**.
     Paragraphs are important in Markdown, so line spacing is used to detect paragraph boundaries.
     Paragraph detection criteria:
     - Larger‑than‑normal line spacing → paragraph break
     - Indentation → possible new paragraph
3. Convert extracted text elements into Markdown format.
   - Insert line breaks for each paragraph
   - Reconstruct Markdown structures such as headings, lists, and tables
4. Save the converted Markdown file to the `./output_md/` folder.

---

## Library Structure

|Purpose|Library|Reason|
|---|---|---|
|Extract text with coordinates|PyMuPDF (fitz)|Fast and highly accurate|
|Detailed layout analysis|pdfminer.six|Rich character‑level information|
|Table extraction|Camelot / Tabula|Strong for PDFs with many tables|

To maximize the quality of PDF → Markdown conversion, combining multiple libraries is overwhelmingly advantageous.

### Why You Should Combine Libraries

A PDF is not a “structured document” but a collection of drawing commands.
Therefore, using only one library often leads to weaknesses:

|Library|Strengths|Weaknesses|
|---|---|---|
|PyMuPDF (fitz)|Fast, accurate coordinates, strong image extraction|Minimal layout analysis|
|pdfminer.six|Rich character‑level details (font, coordinates)|Slow, weak at table extraction|
|Camelot / Tabula|Specialized for table extraction|Cannot handle non‑table content|

---

## System Requirements

- Windows 10 or later
- Internet connection (required for initial setup)

---
