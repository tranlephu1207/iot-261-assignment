"""Fill the course report template (.docx) with the content of BaoCao.md.

Usage: python3 build_docx.py <template.docx> [output.docx]
"""

import copy
import re
import sys
from pathlib import Path

import docx
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Emu
from docx.text.paragraph import Paragraph

HERE = Path(__file__).resolve().parent
SOURCE = HERE / "BaoCao.md"
DEFAULT_OUTPUT = HERE / "BaoCao_BaiTapLon_IoT.docx"

MARKER_PREFIXES = ("[ĐIỀN", "[MINH CHỨNG", "[CẦN CHỐT")
MARKER_COLOR = "C0504D"
CODE_FONT = "Consolas"
BODY_SIZE = 26
TABLE_SIZE = 22
CAPTION_SIZE = 22
CODE_BLOCK_SIZE = 18
TABLE_WIDTH = 9354
MIN_COLUMN_WIDTH = 700
MAX_IMAGE_WIDTH = Emu(5900000)
MAX_IMAGE_HEIGHT = Emu(7200000)
HEADER_FILL = "038192"
HEADER_BORDER = "8FB8BD"
SKIPPED_CODE_SECTIONS = ("2.1.", "2.2.")
FIRST_CHAPTER = "CHƯƠNG 1"

INLINE_TOKEN = re.compile(r"(`[^`]+`|\*\*.+?\*\*|(?<!\*)\*[^*\s][^*]*\*(?!\*))")
CAPTION = re.compile(r"^(`\[MINH CHỨNG\]`\s*)?\*\*(Hình|Bảng) \d")
IMAGE = re.compile(r"^!\[[^\]]*\]\(([^)]+)\)\s*$")
LIST_ITEM = re.compile(r"^(\s*)([-*]|\d+\.)\s+(.*)$")
HEADING = re.compile(r"^(#{1,4})\s+(.*)$")
TABLE_DIVIDER = re.compile(r"^\|?\s*:?-{3,}")


def element(tag, **attrs):
    node = OxmlElement(tag)
    for key, value in attrs.items():
        node.set(qn("w:" + key), str(value))
    return node


def split_row(line):
    cells, current, in_code = [], "", False
    for char in line.strip().strip("|"):
        if char == "`":
            in_code = not in_code
        if char == "|" and not in_code:
            cells.append(current.strip())
            current = ""
        else:
            current += char
    cells.append(current.strip())
    return cells


def parse_blocks(lines):
    blocks, index = [], 0
    while index < len(lines):
        line = lines[index]
        stripped = line.strip()
        if not stripped or stripped == "---":
            index += 1
        elif stripped.startswith("```"):
            index += 1
            code = []
            while index < len(lines) and not lines[index].strip().startswith("```"):
                code.append(lines[index])
                index += 1
            index += 1
            blocks.append(("code", code))
        elif HEADING.match(line):
            match = HEADING.match(line)
            blocks.append(("heading", len(match.group(1)), match.group(2).strip()))
            index += 1
        elif stripped.startswith("|"):
            rows = []
            while index < len(lines) and lines[index].strip().startswith("|"):
                if not TABLE_DIVIDER.match(lines[index].strip()):
                    rows.append(split_row(lines[index]))
                index += 1
            blocks.append(("table", rows))
        elif IMAGE.match(stripped):
            blocks.append(("image", IMAGE.match(stripped).group(1)))
            index += 1
        elif stripped.startswith(">"):
            quote = []
            while index < len(lines) and lines[index].strip().startswith(">"):
                quote.append(lines[index].strip().lstrip(">").strip())
                index += 1
            blocks.append(("quote", " ".join(quote)))
        elif LIST_ITEM.match(line):
            match = LIST_ITEM.match(line)
            level = 1 if len(match.group(1)) >= 2 else 0
            ordered = match.group(2)[0].isdigit()
            text = match.group(3)
            index += 1
            while index < len(lines) and lines[index].startswith("  ") and lines[index].strip() \
                    and not LIST_ITEM.match(lines[index]):
                text += " " + lines[index].strip()
                index += 1
            blocks.append(("item", level, ordered, text))
        else:
            text = [stripped]
            index += 1
            while index < len(lines) and lines[index].strip() and not re.match(
                    r"^(\s*([-*]|\d+\.)\s|#|\||```|>|!\[|---$)", lines[index]):
                text.append(lines[index].strip())
                index += 1
            blocks.append(("para", " ".join(text)))
    return blocks


class ReportBuilder:
    def __init__(self, template_path):
        self.document = docx.Document(str(template_path))
        self.body = self.document.element.body
        self.blocks = parse_blocks(SOURCE.read_text(encoding="utf-8").splitlines())
        self.bullet_num = None
        self.missing_images = []

    def top_level(self):
        return [child for child in self.body.iterchildren() if child.tag != qn("w:sectPr")]

    def text_of(self, node):
        return "".join(text.text or "" for text in node.iter(qn("w:t"))).strip()

    def add_runs(self, paragraph, text, size, bold=False, italic=False, color=None):
        for token in INLINE_TOKEN.split(text):
            if not token:
                continue
            run_bold, run_italic, code, marker = bold, italic, False, False
            if token.startswith("`") and token.endswith("`") and len(token) > 2:
                token = token[1:-1]
                marker = token.startswith(MARKER_PREFIXES)
                code = not marker
            elif token.startswith("**") and token.endswith("**") and len(token) > 4:
                self.add_runs(paragraph, token[2:-2], size, True, italic, color)
                continue
            elif token.startswith("*") and token.endswith("*") and len(token) > 2:
                self.add_runs(paragraph, token[1:-1], size, bold, True, color)
                continue
            run = element("w:r")
            properties = element("w:rPr")
            if code:
                properties.append(element("w:rFonts", ascii=CODE_FONT, hAnsi=CODE_FONT,
                                          eastAsia=CODE_FONT, cs=CODE_FONT))
            if run_bold:
                properties.append(element("w:b"))
                properties.append(element("w:bCs"))
            if run_italic:
                properties.append(element("w:i"))
                properties.append(element("w:iCs"))
            if marker:
                properties.append(element("w:color", val=MARKER_COLOR))
            elif color:
                properties.append(element("w:color", val=color))
            run_size = size - 3 if code else size
            properties.append(element("w:sz", val=run_size))
            properties.append(element("w:szCs", val=run_size))
            if marker:
                properties.append(element("w:highlight", val="yellow"))
            run.append(properties)
            text_node = element("w:t")
            text_node.text = token
            text_node.set(qn("xml:space"), "preserve")
            run.append(text_node)
            paragraph.append(run)

    def paragraph(self, text="", size=BODY_SIZE, align="both", before=None, after=100,
                  style=None, italic=False, bold=False, indent=None, hanging=None, keep_next=False):
        node = element("w:p")
        properties = element("w:pPr")
        if style:
            properties.append(element("w:pStyle", val=style))
        if keep_next:
            properties.append(element("w:keepNext"))
        if style is None:
            spacing = element("w:spacing", after=after)
            if before is not None:
                spacing.set(qn("w:before"), str(before))
            properties.append(spacing)
        if indent is not None:
            ind = element("w:ind", left=indent)
            if hanging:
                ind.set(qn("w:hanging"), str(hanging))
            properties.append(ind)
        if align and style is None:
            properties.append(element("w:jc", val=align))
        node.append(properties)
        if style:
            run = element("w:r")
            text_node = element("w:t")
            text_node.text = text
            run.append(text_node)
            node.append(run)
        elif text:
            self.add_runs(node, text, size, bold=bold, italic=italic)
        return node

    def page_break(self):
        node = element("w:p")
        run = element("w:r")
        run.append(element("w:br", type="page"))
        node.append(run)
        return node

    def numbering_id(self, ordered):
        numbering = self.document.part.numbering_part.element
        abstract_ids = [int(n.get(qn("w:abstractNumId"))) for n in numbering.findall(qn("w:abstractNum"))]
        num_ids = [int(n.get(qn("w:numId"))) for n in numbering.findall(qn("w:num"))]
        abstract_id = max(abstract_ids, default=0) + 1
        num_id = max(num_ids, default=0) + 1
        abstract = element("w:abstractNum", abstractNumId=abstract_id)
        abstract.append(element("w:multiLevelType", val="hybridMultilevel"))
        for level in range(2):
            lvl = element("w:lvl", ilvl=level)
            lvl.append(element("w:start", val=1))
            lvl.append(element("w:numFmt", val="decimal" if ordered else "bullet"))
            lvl.append(element("w:lvlText", val=f"%{level + 1}." if ordered else ("•" if level == 0 else "–")))
            lvl.append(element("w:lvlJc", val="left"))
            lvl_ppr = element("w:pPr")
            lvl_ppr.append(element("w:ind", left=500 + 400 * level, hanging=300))
            lvl.append(lvl_ppr)
            abstract.append(lvl)
        first_num = numbering.find(qn("w:num"))
        if first_num is not None:
            first_num.addprevious(abstract)
        else:
            numbering.append(abstract)
        num = element("w:num", numId=num_id)
        num.append(element("w:abstractNumId", val=abstract_id))
        numbering.append(num)
        return num_id

    def list_item(self, text, level, num_id):
        node = self.paragraph(text, after=60)
        properties = node.find(qn("w:pPr"))
        num_pr = element("w:numPr")
        num_pr.append(element("w:ilvl", val=level))
        num_pr.append(element("w:numId", val=num_id))
        properties.insert(0, num_pr)
        return node

    def code_lines(self, lines):
        nodes = []
        for line in lines:
            node = element("w:p")
            properties = element("w:pPr")
            properties.append(element("w:shd", val="clear", color="auto", fill="F2F2F2"))
            properties.append(element("w:spacing", after=0))
            properties.append(element("w:ind", left=280))
            node.append(properties)
            run = element("w:r")
            run_properties = element("w:rPr")
            run_properties.append(element("w:rFonts", ascii=CODE_FONT, hAnsi=CODE_FONT,
                                          eastAsia=CODE_FONT, cs=CODE_FONT))
            run_properties.append(element("w:sz", val=CODE_BLOCK_SIZE))
            run_properties.append(element("w:szCs", val=CODE_BLOCK_SIZE))
            run.append(run_properties)
            text_node = element("w:t")
            text_node.text = line
            text_node.set(qn("xml:space"), "preserve")
            run.append(text_node)
            node.append(run)
            nodes.append(node)
        nodes.append(self.paragraph("", after=60))
        return nodes

    def column_widths(self, rows):
        count = max(len(row) for row in rows)
        weights = []
        for column in range(count):
            cells = [row[column] for row in rows if column < len(row)]
            longest_word = max((len(word) for cell in cells for word in cell.split()), default=1)
            longest_cell = max((len(cell) for cell in cells), default=1)
            weights.append(max(min(longest_cell, 60), min(longest_word, 24), 4))
        widths = [max(MIN_COLUMN_WIDTH, int(TABLE_WIDTH * weight / sum(weights))) for weight in weights]
        scale = TABLE_WIDTH / sum(widths)
        widths = [int(width * scale) for width in widths]
        widths[-1] += TABLE_WIDTH - sum(widths)
        return widths

    def table_cell(self, text, width, header):
        cell = element("w:tc")
        properties = element("w:tcPr")
        properties.append(element("w:tcW", w=width, type="dxa"))
        if header:
            borders = element("w:tcBorders")
            for side in ("top", "left", "bottom", "right"):
                borders.append(element("w:" + side, val="single", sz=4, space=0, color=HEADER_BORDER))
            properties.append(borders)
            properties.append(element("w:shd", val="clear", color="auto", fill=HEADER_FILL))
        margins = element("w:tcMar")
        for side, value in (("top", 60), ("left", 100), ("bottom", 60), ("right", 100)):
            margins.append(element("w:" + side, w=value, type="dxa"))
        properties.append(margins)
        properties.append(element("w:vAlign", val="center"))
        cell.append(properties)
        paragraph = element("w:p")
        paragraph_properties = element("w:pPr")
        paragraph_properties.append(element("w:jc", val="center" if header or len(text) <= 12 else "left"))
        paragraph.append(paragraph_properties)
        if header:
            self.add_runs(paragraph, text, TABLE_SIZE, bold=True, color="FFFFFF")
        else:
            self.add_runs(paragraph, text, TABLE_SIZE)
        cell.append(paragraph)
        return cell

    def table(self, rows):
        count = max(len(row) for row in rows)
        rows = [row + [""] * (count - len(row)) for row in rows]
        widths = self.column_widths(rows)
        table = element("w:tbl")
        properties = element("w:tblPr")
        properties.append(element("w:tblW", w=TABLE_WIDTH, type="dxa"))
        borders = element("w:tblBorders")
        for side in ("top", "left", "bottom", "right", "insideH", "insideV"):
            borders.append(element("w:" + side, val="single", sz=4, space=0, color="auto"))
        properties.append(borders)
        properties.append(element("w:tblLayout", type="fixed"))
        table.append(properties)
        grid = element("w:tblGrid")
        for width in widths:
            grid.append(element("w:gridCol", w=width))
        table.append(grid)
        for row_index, row in enumerate(rows):
            table_row = element("w:tr")
            row_properties = element("w:trPr")
            row_properties.append(element("w:cantSplit"))
            if row_index == 0:
                row_properties.append(element("w:tblHeader"))
            table_row.append(row_properties)
            for text, width in zip(row, widths):
                table_row.append(self.table_cell(text, width, row_index == 0))
            table.append(table_row)
        return [table, self.paragraph("", after=60)]

    def image(self, relative_path):
        path = (HERE / relative_path).resolve()
        if not path.exists():
            self.missing_images.append(relative_path)
            return [self.paragraph(f"`[MINH CHỨNG]` thiếu ảnh {relative_path}", align="center")]
        node = self.paragraph("", align="center", before=120, after=40, keep_next=True)
        self.body.append(node)
        run = Paragraph(node, self.document).add_run()
        shape = run.add_picture(str(path))
        ratio = min(MAX_IMAGE_WIDTH / shape.width, MAX_IMAGE_HEIGHT / shape.height, 1)
        shape.width, shape.height = int(shape.width * ratio), int(shape.height * ratio)
        self.body.remove(node)
        return [node]

    def render(self, blocks, section_key=""):
        nodes, list_num, previous_kind = [], None, None
        for block in blocks:
            kind = block[0]
            if kind == "item":
                _, level, ordered, text = block
                if previous_kind != "item" or (level == 0 and ordered != list_ordered):
                    list_num = self.numbering_id(ordered)
                    list_ordered = ordered
                if level == 1 and not ordered and list_ordered:
                    if self.bullet_num is None:
                        self.bullet_num = self.numbering_id(False)
                    nodes.append(self.list_item(text, 1, self.bullet_num))
                else:
                    nodes.append(self.list_item(text, level, list_num))
            elif kind == "para":
                text = block[1]
                if CAPTION.match(text):
                    nodes.append(self.paragraph(text.replace("**", ""), size=CAPTION_SIZE, align="center",
                                                after=160, italic=True))
                else:
                    nodes.append(self.paragraph(text))
            elif kind == "quote":
                nodes.append(self.paragraph("Ghi chú: " + block[1], size=BODY_SIZE - 2, italic=True, indent=280))
            elif kind == "code":
                if not section_key.startswith(SKIPPED_CODE_SECTIONS):
                    nodes.extend(self.code_lines(block[1]))
            elif kind == "table":
                nodes.extend(self.table(block[1]))
            elif kind == "image":
                nodes.extend(self.image(block[1]))
            previous_kind = kind
        return nodes

    def section_blocks(self, title_prefix):
        collected, inside, level = [], False, 0
        for block in self.blocks:
            if block[0] == "heading":
                if inside and block[1] <= level:
                    break
                if not inside and block[2].lower().startswith(title_prefix.lower()):
                    inside, level = True, block[1]
                    continue
            if inside:
                collected.append(block)
        return collected

    def first_table(self, title_prefix):
        return next(block[1] for block in self.section_blocks(title_prefix) if block[0] == "table")

    def set_paragraph_text(self, paragraph, text):
        runs = paragraph.findall(qn("w:r"))
        size, bold = BODY_SIZE, False
        if runs:
            properties = runs[0].find(qn("w:rPr"))
            if properties is not None:
                size_node = properties.find(qn("w:sz"))
                size = int(size_node.get(qn("w:val"))) if size_node is not None else BODY_SIZE
                bold = properties.find(qn("w:b")) is not None
        for run in runs:
            paragraph.remove(run)
        self.add_runs(paragraph, text, size, bold=bold)

    def set_cell(self, cell, text):
        paragraphs = cell.findall(qn("w:p"))
        for extra in paragraphs[1:]:
            cell.remove(extra)
        self.set_paragraph_text(paragraphs[0], text)

    def template_table_after(self, heading_text, skip=0):
        found, seen = False, 0
        for node in self.top_level():
            if node.tag == qn("w:p") and self.text_of(node).startswith(heading_text):
                found = True
            elif found and node.tag == qn("w:tbl") and len(node.findall(qn("w:tr"))) > 1:
                if seen == skip:
                    return node
                seen += 1
        raise ValueError(f"No table after {heading_text}")

    def rows_of(self, table):
        return [row.findall(qn("w:tc")) for row in table.findall(qn("w:tr"))]

    def fill_cover(self):
        cover = self.section_blocks("Trang bìa")
        title = next(block[1] for block in cover if block[0] == "para" and block[1].startswith("ĐỀ TÀI"))
        title = re.sub(r"`[^`]*`", "", title.split(":", 1)[1]).replace("**", "").strip()
        date_line = next(block[1] for block in cover if block[0] == "para" and block[1].startswith("TP. Hồ Chí Minh"))
        for node in self.top_level():
            if node.tag != qn("w:p"):
                continue
            text = self.text_of(node)
            if text.startswith("[TÊN ĐỀ TÀI"):
                self.set_paragraph_text(node, title)
            elif text.startswith("TP. Hồ Chí Minh, tháng"):
                self.set_paragraph_text(node, date_line)
                break

    def fill_submission(self):
        source = {row[0]: row[1] for row in self.first_table("Thông tin nộp bài")[1:]}
        for cells in self.rows_of(self.template_table_after("THÔNG TIN NỘP BÀI"))[1:]:
            label = self.text_of(cells[0])
            value = next((v for k, v in source.items() if k[:12] == label[:12]), None)
            if value and not value.startswith("`[ĐIỀN]`"):
                self.set_cell(cells[1], value)

    def fill_assignment(self):
        source = self.first_table("Bảng phân công công việc")[1:]
        rows = self.rows_of(self.template_table_after("BẢNG PHÂN CÔNG CÔNG VIỆC"))[1:]
        for cells, row in zip(rows, source):
            self.fill_known_cells(cells, row, (1, 2, 3, 4))

    def fill_known_cells(self, cells, row, columns):
        for column in columns:
            if column < len(row) and "[ĐIỀN]" not in row[column]:
                self.set_cell(cells[column], row[column])

    def fill_members(self):
        source = self.first_table("Trang bìa")[1:]
        for node in self.top_level():
            if node.tag != qn("w:tbl"):
                continue
            rows = self.rows_of(node)
            if rows and "Email" in "".join(self.text_of(cell) for cell in rows[0]):
                for cells, row in zip(rows[1:], source):
                    self.fill_known_cells(cells, row, (1, 2, 3))
                return
        raise ValueError("No member table on the cover page")

    def fill_assessment(self):
        source = {}
        for prefix in ("Bảng A.", "Bảng B."):
            for row in self.first_table(prefix)[1:]:
                source[row[0]] = row
        for skip in (0, 1):
            table = self.template_table_after("BẢNG TỰ ĐÁNH GIÁ", skip)
            table.find(qn("w:tblPr")).find(qn("w:tblCellMar")).addprevious(element("w:tblLayout", type="fixed"))
            for cells in self.rows_of(table)[1:]:
                row = source.get(self.text_of(cells[0]))
                if row and len(cells) == 6:
                    for column in (3, 4, 5):
                        self.set_cell(cells[column], row[column])
        total = next(block[1] for block in self.section_blocks("Bảng tự đánh giá")
                     if block[0] == "para" and block[1].startswith("**Tổng điểm"))
        for node in self.top_level():
            if node.tag == qn("w:p") and self.text_of(node).startswith("Tổng điểm tự đánh giá"):
                for run in node.findall(qn("w:r")):
                    node.remove(run)
                self.add_runs(node, total, BODY_SIZE)

    def fill_abbreviations(self):
        source = self.first_table("Danh mục từ viết tắt")[1:]
        table = self.template_table_after("DANH MỤC TỪ VIẾT TẮT")
        rows = table.findall(qn("w:tr"))
        sample = rows[1]
        for row in rows[1:]:
            table.remove(row)
        for abbreviation, meaning in sorted(source, key=lambda row: row[0].lower()):
            row = copy.deepcopy(sample)
            cells = row.findall(qn("w:tc"))
            self.set_cell(cells[0], abbreviation)
            self.set_cell(cells[1], meaning)
            table.append(row)

    def remove_guidance(self):
        for node in self.top_level():
            if node.tag == qn("w:tbl") and len(node.findall(qn("w:tr"))) == 1 \
                    and self.text_of(node).startswith("Hướng dẫn"):
                following = node.getnext()
                self.body.remove(node)
                if following is not None and following.tag == qn("w:p") and not self.text_of(following) \
                        and not following.findall(".//" + qn("w:br")):
                    self.body.remove(following)

    def replace_chapters(self):
        section_properties = self.body.find(qn("w:sectPr"))
        removing = False
        for node in self.top_level():
            if node.tag == qn("w:p") and self.text_of(node).upper().startswith(FIRST_CHAPTER):
                removing = True
            if removing:
                self.body.remove(node)
        start = next(index for index, block in enumerate(self.blocks)
                     if block[0] == "heading" and block[1] == 1 and block[2].upper().startswith(FIRST_CHAPTER))
        pending, key, first = [], "", True

        def flush():
            for rendered in self.render(pending, key):
                section_properties.addprevious(rendered)
            pending.clear()

        for block in self.blocks[start:]:
            if block[0] != "heading":
                pending.append(block)
                continue
            flush()
            _, level, title = block
            key = title
            if level == 1:
                if not first:
                    section_properties.addprevious(self.page_break())
                first = False
                section_properties.addprevious(self.paragraph(title.upper(), style="Heading1"))
            else:
                section_properties.addprevious(self.paragraph(title, style=f"Heading{min(level, 3)}"))
        flush()

    def build(self, output_path):
        self.fill_cover()
        self.fill_members()
        self.fill_submission()
        self.fill_assignment()
        self.fill_assessment()
        self.fill_abbreviations()
        self.remove_guidance()
        self.replace_chapters()
        self.document.save(str(output_path))
        return self.missing_images


def main():
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    output = Path(sys.argv[2]) if len(sys.argv) > 2 else DEFAULT_OUTPUT
    missing = ReportBuilder(Path(sys.argv[1])).build(output)
    print(f"Wrote {output}")
    for path in missing:
        print(f"Missing image: {path}")


if __name__ == "__main__":
    main()
