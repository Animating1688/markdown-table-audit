# markdown-table-audit

[中文](#中文文档) | [English](#english-documentation)

---

## 中文文档

### 这个项目是什么

`markdown-table-audit` 是一个给 AI 助手（QwenPaw、AgentScope 等）使用的 Skill，同时附带一个可以直接运行的 Python 脚本。它专门检查 Markdown 文档里的表格形状是否正确：表头、分隔行和数据行的列数是否一致，表头有没有重复。

你可以把它理解成一个「Markdown 表格体检工具」：它只报告问题，不自动修改文件。

### 为什么需要它

Markdown 表格是用竖线 `|` 写出来的，例如：

```markdown
| 姓名 | 城市 |
| --- | --- |
| 张三 | 北京 |
```

它很容易被改坏：

- 某一行少写了一个竖线，列数就变了。
- 分隔行（`| --- | --- |`）少了一列，整张表可能无法渲染。
- 表头有两列重名，阅读时容易混淆。
- 表格里多了一个 `|`，或者某一行多写了一个单元格，肉眼很难发现。

这些错误在 GitHub、文档网站、README 里通常表现为「表格错位」「整张表不显示」「列跑到别的地方」。这个工具可以快速扫描整个文档目录，把有问题的文件和行号列出来。

### 它做什么

1. 扫描指定目录（或单个文件）下的所有 `.md` 文件。
2. 跳过代码块（``` 或 ~~~ 包裹的内容），避免把示例代码里的表格当成真表格。
3. 识别 Markdown 表格：表头行 + 分隔行 + 数据行。
4. 检查：
   - 分隔行的列数是否与表头一致；
   - 每一数据行的列数是否与表头一致；
   - 表头是否有重复列名。
5. 输出文本报告或 JSON 报告，包含文件路径、行号、问题代码和说明。

### 它不做什么

- **不自动修复表格**，只报告问题。
- **不检查表格内容**（不核对数字、不检查链接、不检查事实）。
- **不处理 HTML 表格**（`<table>`）。
- **不处理复杂嵌套表格**或非常规 Markdown 方言。
- **不检查 Markdown 链接、图片、锚点**（那是另一个工具的事）。
- **不修改任何文件**，只读。
- **不联网**。

### 适合谁

- 写 README、文档、Wiki 的人。
- 经常用 Markdown 写表格的人。
- 用 QwenPaw/AgentScope 的 AI 助手维护文档的人。
- 想在 CI 里检查 Markdown 表格结构的人。

### 在 QwenPaw / AgentScope 里使用

1. 在 AgentScope Platform 的 Skill 广场打开 `markdown-table-audit` 页面，按平台提示安装到 QwenPaw（也可以把本仓库打包成 zip 上传到 Skill 市场）。
2. 确认 Skill 已经启用。
3. 直接对 AI 助手说：
   - 「检查这个目录里的 Markdown 表格有没有列数不对：/path/to/docs」
   - 「README 里的表格错位了，帮我找出来」
   - 「看看这份文档有没有重复表头」
   - 「检查 Markdown 表格的分隔行」
4. AI 会运行只读检查，把报告给你看；它不会自动改文件，你可以根据报告手动修复。

### 不想用 AI，直接运行脚本（零基础）

#### 第一步：准备 Python

本脚本只需要 Python，不需要安装任何第三方库。

- 检查是否已安装：
  - macOS/Linux：打开终端，输入 `python3 --version`
  - Windows：打开 PowerShell，输入 `py --version` 或 `python --version`
- 如果提示找不到命令，请到 [python.org](https://www.python.org/downloads/) 下载安装 Python。建议安装 Python 3.11 或更高版本（3.10 也可以运行本脚本）。
- Windows 安装时请勾选「Add Python to PATH」。

#### 第二步：打开终端

- **macOS**：打开「终端」（Terminal）。可以在「应用程序 → 实用工具」里找到，也可以用 Spotlight 搜索「终端」。
- **Windows**：打开「PowerShell」或「命令提示符」。
- **Linux**：打开 Terminal。

#### 第三步：进入项目文件夹

把仓库解压到一个你找得到的位置，例如 `Downloads/markdown-table-audit`。

```bash
cd "/path/to/markdown-table-audit"
```

Windows 示例：

```powershell
cd "C:\Users\你的用户名\Downloads\markdown-table-audit"
```

#### 第四步：运行检查

检查整个文档目录：

```bash
python3 scripts/markdown_table_audit.py "/path/to/your/docs"
```

Windows 示例：

```powershell
py scripts\markdown_table_audit.py "C:\Users\你的用户名\Documents\docs"
```

也可以只检查一个文件：

```bash
python3 scripts/markdown_table_audit.py "/path/to/README.md"
```

这一步**不会修改任何文件**。

#### 第五步：看懂报告

报告示例：

```text
Root: /path/to/docs
Markdown files: 1
Tables found: 1
Issues: 1
- /path/to/docs/sample-table.md:5: row-columns: row has 3 columns, header has 2
```

每一项的含义：

| 报告项 | 含义 |
| --- | --- |
| Root | 你传入的目录或文件路径 |
| Markdown files | 扫描了多少个 `.md` 文件 |
| Tables found | 找到了多少张表格 |
| Issues | 发现了多少个问题 |
| 问题行 | 文件路径:行号: 问题代码: 说明 |

问题代码含义：

| 代码 | 含义 |
| --- | --- |
| `separator-columns` | 分隔行的列数和表头列数不一致 |
| `duplicate-header` | 表头里有重复的列名 |
| `row-columns` | 某一数据行的列数和表头列数不一致 |

#### 示例：一个列数不对的表格

假设 `sample-table.md` 内容是：

```markdown
# 示例文档

| 姓名 | 城市 |
| --- | --- |
| 张三 | 北京 | 多余一列 |
```

运行：

```bash
python3 scripts/markdown_table_audit.py "sample-table.md"
```

输出：

```text
Root: sample-table.md
Markdown files: 1
Tables found: 1
Issues: 1
- sample-table.md:5: row-columns: row has 3 columns, header has 2
```

意思是：第 5 行的数据有 3 列，但表头只有 2 列。修复方法是把这一行改成两列：

```markdown
| 姓名 | 城市 |
| --- | --- |
| 张三 | 北京 |
```

再次运行，应该看到 `Issues: 0`。

#### 输出 JSON

```bash
python3 scripts/markdown_table_audit.py "/path/to/docs" --json
```

JSON 里包含 `root`、`files_scanned`、`tables_found` 和 `issues` 列表，适合脚本或 CI 使用。

#### 常见错误与解决办法

| 现象 | 原因 | 解决办法 |
| --- | --- | --- |
| `python3: command not found` | 没装 Python，或 Python 不在 PATH | 安装 Python；Windows 可试 `py` 或 `python` |
| `Error: path not found` | 路径写错，或路径有空格但没加引号 | 检查路径；用双引号包住路径 |
| 报告里没有问题，但表格仍然显示不对 | 可能是 HTML 表格、复杂嵌套表格或 Markdown 方言差异 | 本工具只检查基础 Markdown 表格；复杂情况需要手动检查 |
| 代码块里的表格被报告了 | 代码块没有被正确识别 | 确认代码块使用成对的 ``` 或 ~~~ 包裹 |
| 表格没有首尾竖线 | 本工具支持没有首尾竖线的表格，但极少数写法可能不同 | 必要时给表格加上首尾竖线再检查 |

### 工作原理

1. 逐行读取 Markdown，识别 fenced code block（``` 或 ~~~）并跳过其中的内容。
2. 找到「包含 `|` 的行」且下一行是分隔行（例如 `| --- | --- |`）时，认为是一张表格。
3. 把表头、分隔行、数据行按 `|` 拆分成单元格。
4. 比较分隔行和数据行的列数与表头列数。
5. 检查表头是否有重复列名。
6. 输出问题列表。

### 安全与隐私

- 完全离线运行，不访问网络。
- 不安装第三方 Python 包。
- 只读，不修改任何文件。
- 不上传、不收集、不记录你的数据。
- 处理的是本地文件，请你自己确认文件权限和备份。

### 仓库结构

```text
markdown-table-audit/
├── SKILL.md
├── README.md
├── CHANGELOG.md
├── VERSION
├── LICENSE
├── scripts/
│   └── markdown_table_audit.py
└── tests/
    └── test_markdown_table_audit.py
```

### 运行测试

```bash
cd markdown-table-audit
python3 -m unittest discover -s tests -v
```

预期会看到 4 项测试全部通过。

### 版本与许可

- 当前版本：`1.0.0`
- 许可：Apache License 2.0（见 `LICENSE`）
- 变更记录：见 `CHANGELOG.md`

### 常见问题（FAQ）

**问：会自动修改我的表格吗？**
不会。它只报告问题，不会写文件。

**问：能检查表格里的链接吗？**
不能。这个工具只检查表格形状；链接检查请使用专门的链接检查工具。

**问：能检查 HTML 表格吗？**
不能。它只处理 Markdown 竖线表格。

**问：代码块里的表格会检查吗？**
不会。代码块里的内容会被跳过，避免把示例代码当成真表格。

**问：支持没有首尾竖线的表格吗？**
支持。例如 `姓名 | 城市` 这种写法也能识别；但建议使用标准写法 `| 姓名 | 城市 |`，兼容性更好。

**问：能批量检查整个目录吗？**
可以。传入目录即可递归扫描所有 `.md` 文件。

**问：需要联网吗？需要安装第三方库吗？**
不需要。只需要 Python 标准库。

---

## English Documentation

### What this project is

`markdown-table-audit` is a Skill for AI assistants (QwenPaw, AgentScope, etc.) and a standalone Python script. It checks whether Markdown tables are structurally sound: whether the header, separator row, and data rows have the same number of columns, and whether the header contains duplicate names.

Think of it as a Markdown table health check: it reports problems and does not modify files.

### Why it is needed

Markdown tables are written with pipes `|`, for example:

```markdown
| Name | City |
| --- | --- |
| Alice | Beijing |
```

They are easy to break:

- A missing pipe on one row changes the column count.
- A separator row (`| --- | --- |`) with one column too few can break rendering.
- Duplicate header names confuse readers.
- An extra `|` or an extra cell on a row is hard to spot by eye.

In GitHub, documentation sites, and READMEs, these mistakes often show up as a shifted table, a table that does not render, or columns jumping to the wrong place. This tool scans a whole docs directory and reports the file and line number of each issue.

### What it does

1. Scans all `.md` files under a directory (or a single file).
2. Skips fenced code blocks (``` or ~~~) so example tables inside code are not treated as real tables.
3. Recognizes Markdown tables: a header row, a separator row, and data rows.
4. Checks:
   - whether the separator row has the same column count as the header;
   - whether each data row has the same column count as the header;
   - whether the header contains duplicate column names.
5. Prints a text report or JSON report with file path, line number, issue code, and message.

### What it does not do

- **It does not auto-fix tables**; it only reports issues.
- **It does not check table content** (numbers, links, facts).
- **It does not handle HTML tables** (`<table>`).
- **It does not handle complex nested tables** or unusual Markdown dialects.
- **It does not check Markdown links, images, or anchors** (use a dedicated link checker).
- **It does not modify any file**; it is read-only.
- **No network access.**

### Who it is for

- People writing READMEs, docs, or wikis.
- People who frequently write tables in Markdown.
- QwenPaw/AgentScope users who maintain docs with an AI assistant.
- Anyone who wants to check Markdown table structure in CI.

### Using it in QwenPaw / AgentScope

1. Open the `markdown-table-audit` page in the AgentScope Platform Skill Market and install it into QwenPaw (or upload this repository as a zip to the Skill Market).
2. Make sure the Skill is enabled.
3. Ask the AI assistant:
   - "Check the Markdown tables in this folder for column-count problems: /path/to/docs"
   - "The table in README is misaligned; find the broken rows."
   - "Check this document for duplicate table headers."
   - "Check the separator rows in my Markdown tables."
4. The AI runs a read-only check and shows you the report; it does not modify files automatically. Fix the rows manually based on the report.

### Running the script directly (no programming experience needed)

#### Step 1: Prepare Python

This script only needs Python; no third-party packages are required.

- Check whether Python is installed:
  - macOS/Linux: open Terminal and run `python3 --version`
  - Windows: open PowerShell and run `py --version` or `python --version`
- If the command is not found, download Python from [python.org](https://www.python.org/downloads/). Python 3.11 or newer is recommended (3.10 also works).
- On Windows, tick "Add Python to PATH" during installation.

#### Step 2: Open a terminal

- **macOS**: open Terminal (Applications → Utilities, or search with Spotlight).
- **Windows**: open PowerShell or Command Prompt.
- **Linux**: open Terminal.

#### Step 3: Enter the project folder

Unzip the repository to a location you can find, for example `Downloads/markdown-table-audit`.

```bash
cd "/path/to/markdown-table-audit"
```

Windows example:

```powershell
cd "C:\Users\your-name\Downloads\markdown-table-audit"
```

#### Step 4: Run the check

Check a whole docs directory:

```bash
python3 scripts/markdown_table_audit.py "/path/to/your/docs"
```

Windows example:

```powershell
py scripts\markdown_table_audit.py "C:\Users\your-name\Documents\docs"
```

Or check a single file:

```bash
python3 scripts/markdown_table_audit.py "/path/to/README.md"
```

This step **does not modify any file**.

#### Step 5: Read the report

Example report:

```text
Root: /path/to/docs
Markdown files: 1
Tables found: 1
Issues: 1
- /path/to/docs/sample-table.md:5: row-columns: row has 3 columns, header has 2
```

Meaning of each line:

| Report item | Meaning |
| --- | --- |
| Root | The directory or file you passed in |
| Markdown files | Number of `.md` files scanned |
| Tables found | Number of tables found |
| Issues | Number of issues found |
| Issue line | File path:line: issue code: message |

Issue codes:

| Code | Meaning |
| --- | --- |
| `separator-columns` | The separator row has a different column count from the header |
| `duplicate-header` | The header contains duplicate column names |
| `row-columns` | A data row has a different column count from the header |

#### Example: a table with a wrong column count

Suppose `sample-table.md` contains:

```markdown
# Sample document

| Name | City |
| --- | --- |
| Alice | Beijing | extra column |
```

Run:

```bash
python3 scripts/markdown_table_audit.py "sample-table.md"
```

Output:

```text
Root: sample-table.md
Markdown files: 1
Tables found: 1
Issues: 1
- sample-table.md:5: row-columns: row has 3 columns, header has 2
```

This means line 5 has 3 columns while the header has 2. Fix the row to two columns:

```markdown
| Name | City |
| --- | --- |
| Alice | Beijing |
```

Run again; you should see `Issues: 0`.

#### JSON output

```bash
python3 scripts/markdown_table_audit.py "/path/to/docs" --json
```

The JSON contains `root`, `files_scanned`, `tables_found`, and an `issues` list, suitable for scripts or CI.

#### Common errors and fixes

| Symptom | Cause | Fix |
| --- | --- | --- |
| `python3: command not found` | Python is not installed or not on PATH | Install Python; on Windows try `py` or `python` |
| `Error: path not found` | Wrong path or unquoted spaces | Check the path; wrap it in double quotes |
| No issues reported, but the table still renders wrong | It may be an HTML table, a complex nested table, or a Markdown dialect difference | This tool only checks basic Markdown tables; inspect complex cases manually |
| A table inside a code block is reported | The code block was not recognized | Make sure the code block is wrapped in matching ``` or ~~~ fences |
| Table has no leading/trailing pipes | This tool supports such tables, but a few unusual styles may differ | Add leading/trailing pipe characters and check again if needed |

### How it works

1. Reads Markdown line by line, recognizes fenced code blocks (``` or ~~~), and skips their contents.
2. Treats a line containing `|` followed by a separator row (for example `| --- | --- |`) as a table.
3. Splits the header, separator, and data rows into cells on `|`.
4. Compares the separator and data-row column counts with the header column count.
5. Checks the header for duplicate column names.
6. Prints the issue list.

### Safety and privacy

- Fully offline; no network access.
- No third-party Python packages.
- Read-only; does not modify any file.
- No upload, collection, or logging of your data.
- You are working with local files; check file permissions and keep backups.

### Repository layout

```text
markdown-table-audit/
├── SKILL.md
├── README.md
├── CHANGELOG.md
├── VERSION
├── LICENSE
├── scripts/
│   └── markdown_table_audit.py
└── tests/
    └── test_markdown_table_audit.py
```

### Running the tests

```bash
cd markdown-table-audit
python3 -m unittest discover -s tests -v
```

You should see 4 tests pass.

### Version and license

- Current version: `1.0.0`
- License: Apache License 2.0 (see `LICENSE`)
- Changelog: see `CHANGELOG.md`

### FAQ

**Will it modify my tables?**
No. It only reports issues and does not write files.

**Can it check links inside tables?**
No. It only checks table shape; use a dedicated link checker for links.

**Can it check HTML tables?**
No. It only handles Markdown pipe tables.

**Will it check tables inside code blocks?**
No. Content inside code blocks is skipped so example code is not treated as a real table.

**Does it support tables without leading/trailing pipes?**
Yes. A table such as `Name | City` is recognized; however, the standard `| Name | City |` form is more compatible.

**Can it scan a whole directory?**
Yes. Pass a directory and it recursively scans all `.md` files.

**Does it need network access or third-party libraries?**
No. It only uses the Python standard library.
