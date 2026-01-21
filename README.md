# PDF to Markdown Tool（テキストと表の再現に特化）

## 概要

このツールは、PDFファイルをMarkdown形式に変換するためのPythonベースのアプリケーションです。

---

## 機能

### インプット

`./input_pdf/` フォルダにPDFファイルを配置します。

### アウトプット

変換されたMarkdownファイルは、`./output_md/` フォルダに保存されます。
ファイル名は元のPDFファイル名に基づきます。

|インプット|アウトプット|
|---|---|
|`sample.pdf`|`sample.md`|

### PDF に含まれる主なコンテンツの種類

1. 📝 テキスト（Text）
   文字そのもの
   フォント、サイズ、位置、色などを指定して配置
  「段落」や「箇条書き」「表」という概念は PDF にはなく、単に“座標に置かれた文字列”の集合
   - PDFには「リスト」という構造は存在しない
     PDF上で箇条書きに見える表現は単に「●」や「・」などの文字をテキストとして置いているだけ
   - PDF には「表」という構造も存在しない
     実態は以下の組み合わせで表現されている場合が多いため、PDFから表を抽出するにはこれらを組み合わせて解析する必要がある
     - 罫線を描画する命令
     - セル内のテキストを描画する命令群
2. 🖼️ 画像（Image / XObject）
   JPEG、PNG などのビットマップ画像
   PDF 内では「XObject」として埋め込まれる
   位置とサイズを指定して配置される
3. 🧱 図形／ベクターグラフィックス（Path / Shape）
    線、四角形、円、多角形などの図形
    PDF 内では「Path」として定義される
    線の太さ、色、塗りつぶしなどを指定して描画される
4. 🔗 リンク（Annotation / Link）
   URL へのリンク
   PDF 内では「Annotation」として定義される
   ページ内の他の場所へのリンクも含まれる
   注釈やポップアップもこのカテゴリに含まれる
5. 📁 フォーム要素（Form Field）
   テキスト入力欄
   チェックボックス
   ドロップダウン
   電子署名欄
6. 📚 メタデータ
   タイトル、著者、キーワード
   PDF の作成日時など

✅まとめ：PDF は以下のようなオブジェクトで構成されています：

- Page（ページ）
- Content Stream（描画命令）
- Font（フォント情報）
- XObject（画像など）
- Annotation（注釈）
- Outline（しおり）
- Metadata
- Form（フォーム）

### 動作仕様

PDFの内容を把握する動作仕様の詳細について説明します。
オブジェクトの種類ごとに、どのように内容を解析し、Markdown形式に変換するかを定義します。
また、再現の対象はテキストコンテンツとその位置情報に重点を置きます。
特に表の形式をMarkdownで再現することを目指します。

- Page（ページ）
  - ページごとに内容を分割し、Markdownのセクションとして扱う
- Content Stream（描画命令）
  - テキスト描画命令を解析し、テキストコンテンツを抽出
-

### 動作内容

プログラムの全体の動作フローは以下の通りです。

1. `./input_pdf/` フォルダ内のPDFファイルをスキャンします。
2. 各PDFファイルに対して以下の処理を行います。
   - PDF をページ単位で読み込む
     PDF はページごとに独立した描画命令を持つため、まずはページ単位で処理するのが基本。
   - テキスト要素を抽出し、位置情報（座標）を保持する
     Markdown 変換では 段落・見出し・リスト を再構築する必要があるため、
     単なるテキスト抽出ではなく 座標付きテキスト を取得するのが重要。
     抽出すべき情報：
     - テキスト文字列
     - x, y 座標（段落判定に必須）
     - 行の高さ
   - テキストを「行」にグルーピングする
     PDF は単語単位でバラバラに配置されていることが多いので、
     座標を使って行単位にまとめる。
     行判定の基準：
     - y 座標の差が一定以下
     - x 座標の増加順に並べる
   - 行を「段落」にグルーピングする
     Markdown では段落が重要なので、行間の距離を使って段落を判定する。
     段落判定の基準：
     - 行間が通常より大きい → 段落区切り
     - インデントがある → 新しい段落の可能性
3. 抽出したテキスト要素をMarkdown形式に変換します。
   - 段落ごとに改行を挿入
   - 見出し、リスト、表などのMarkdown構造を再構築
4. 変換されたMarkdownファイルを `./output_md/` フォルダに保存します。

### 🧪ライブラリ構成

|目的|ライブラリ|理由|
|---|---|---|
|座標付きテキスト抽出|PyMuPDF (fitz)|高速・精度が高い|
|詳細なレイアウト解析|pdfminer.six|文字単位の情報が豊富|
|表抽出|Camelot / Tabula|表が多い PDF に強い|

PDF → Markdown 変換の品質を最大化したいなら、ライブラリは「組み合わせて使う」方が圧倒的に有利です。

#### 🔍 ライブラリを組み合わせるべき理由

PDF は「構造化文書」ではなく、描画命令の集合です。
そのため、1つのライブラリだけでは以下のような弱点が出やすいです。

|ライブラリ|強いところ|弱いところ|
|---|---|---|
|PyMuPDF (fitz)|高速・座標取得が正確・画像抽出が強い|レイアウト解析は最低限|
|pdfminer.six|文字単位の詳細情報（フォント・座標）が豊富|遅い・表抽出が弱い|
|Camelot / Tabula|表抽出に特化|表以外は扱えない|

---

## 動作環境

- Windows 10 以降
- インターネット接続（初回セットアップ時に必要）

---

## 動作確認状況

```mermaid
flowchart LR
  subgraph preinput[./input_prepdf/]
    mdforhtml[sample.md]
    htmlforedoc[sample.html]
    docforepdf[sample.docx]
  end
  subgraph input[./input_pdf/]
    input_pdf[sample_A4.pdf]
  end
  subgraph output[./output_md/]
    output_md[sample_A4.md]
  end
  mdforhtml -->|vscode<br>extension| htmlforedoc
  htmlforedoc -->|手動<br>コピー＆<br>貼り付け| docforepdf
  docforepdf -->|Wordにて<br>PDFへ<br>プリント| input_pdf
  input_pdf -->|⭐本ツール⭐<br>pdf2markdown.py<br>⭐⭐⭐⭐⭐| output_md

```

---

## 開発環境

### 開発環境概要説明

1. このフォルダを任意の場所に展開します。
2. `_setup.bat` をダブルクリックします。
  処理概要
    - [Scoop](https://scoop.sh/)のインストール（未インストールの場合）
    [Scoopとは](https://qiita.com/talesleaves/items/0880bf31359715035a3c) / [Windowsで環境を極力汚さずにPythonを動かす方法 (Scoop編)](https://qiita.com/rhene/items/a5616857981293d06940)
    - gitのインストール（Scoop使用）
    - gitのsslbackendの設定
    [GitでWindowsの認証局ストアに登録されたルート証明書を使用する](https://qiita.com/akayuki/items/1497ea6c53b63e8691bd)
    - versions bucketの追加
    - Pythonのインストール（Scoop使用）
    - 仮想環境の作成（venv）
    - 仮想環境のアクティベート
    - 仮想環境へpipのインストール
    - 必要なPythonパッケージのインストール（`requirements.txt`を使用）
<br>

3. `_start_app.bat` をダブルクリックします。
  処理概要
    - 仮想環境のアクティベート
    - 必要なPythonパッケージのインストール（`requirements.txt`を使用）
    - ツールの起動（`app.py`を実行）
    - 仮想環境のディアクティベート

うまく動作しないときは、`_clean.bat`を実行し、再度`_setup.bat`からやり直してください。

### 開発環境スクリプト関連図

:::mermaid

```mermaid
flowchart LR
    developer[<font size="7">👩‍💻</font><br>開発者]@{ shape: stadium}
    subgraph venv
        cre((<font size="5">➕</font>))
        activate1((<font size="5">▶️</font>))
        subgraph setupvenv [setup on venv]
            installpip[[install pip]]
            installpackages[[pip install -r requirements.txt]]
        end
        deactivate1((<font size="5">⏸️</font>))
        activate2((<font size="5">▶️</font>))
        subgraph startvenv [start on venv]
            python[[python]]
        end
        app.py
        deactivate2((<font size="5">⏸️</font>))
    end
    developer -->|環境構築| _setup.bat
    _setup.bat -->|環境構築| setup_env.ps1
    setup_env.ps1 -->|scoopインストール<br>Pythonインストール| scoop[[scoop]]

    _setup.bat -->|環境構築| setup_venv.ps1
    setup_venv.ps1 -->|Python仮想環境作成| cre

    setup_venv.ps1 -->|仮想環境アクティベート| activate1
    activate1 --> setupvenv
    setup_venv.ps1 -->|pipをインストール| installpip
    setup_venv.ps1 -->|requirements.txtから<br>パッケージインストール| installpackages
    setup_venv.ps1 -->|仮想環境非アクティブ化<br>| deactivate1
    deactivate1 --> setupvenv
    developer -->|コーディング| app.py

    developer -->|スタート| _start_app.bat
    _start_app.bat -->|アプリ起動| start_app.ps1
    start_app.ps1 -->|仮想環境アクティベート<br>| activate2
    activate2 --> startvenv
    start_app.ps1 -->|アプリ起動| python
    python --> app.py
    start_app.ps1 -->|仮想環境非アクティブ化<br>| deactivate2
    deactivate2 --> startvenv
```

:::

### 開発環境スクリプト動作シーケンス図

:::mermaid

```mermaid
 sequenceDiagram

    actor Developer as 開発者<br>👩‍💻
    participant BAT as .bat
    participant SP as .ps1
    participant V as venv
    participant APP as app.py
    participant SC as scoop

    Developer->>BAT: _setup.bat<br>ダブルクリック
    activate BAT
    BAT->>SP: setup_env.ps1<br>環境構築
    activate SP
    SP->>SC: scoop インストール<br>Python インストール
    activate SC
    SP -->>BAT: 完了
    deactivate SP

    BAT->>SP: setup_venv.ps1<br>仮想環境構築
    activate SP
    SP->>V: 仮想環境作成
    activate V
    SP->>V: activate.bat
    activate V
    SP->>V: pipインストール
    SP->>V: パッケージインストール
    SP-XV: deactivate.bat
    deactivate V
    SP -->>BAT: 完了
    deactivate SP
    BAT -->>Developer: 完了
    deactivate BAT

    Developer->>APP: コーディング

    Developer->>BAT: _start_app.bat<br>ダブルクリック
    activate BAT
    BAT->>SP: start_app.ps1<br>ツールスタート
    activate SP
    SP->>V: activate.bat
    activate V
    SP->>V: アプリ起動
    V->>APP: アプリ起動
    activate APP
    deactivate APP
    destroy APP
    APP-->>V: 完了

    SP-XV: deactivate.bat
    deactivate V
    SP-->>BAT: 完了
    deactivate SP
    BAT-->>Developer: 完了
    deactivate BAT

    deactivate V
    deactivate SC
```
:::

---
