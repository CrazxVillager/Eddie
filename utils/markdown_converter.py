import re


def markdown_to_html(text: str) -> str:
    """Convert basic markdown text to HTML."""
    lines = text.split("\n")
    html_lines = []
    in_code_block = False
    in_list = False

    for line in lines:
        # Code blocks (```)
        if line.strip().startswith("```"):
            if in_code_block:
                html_lines.append("</code></pre>")
                in_code_block = False
            else:
                if in_list:
                    html_lines.append("</ul>")
                    in_list = False
                lang = line.strip()[3:].strip()
                lang_attr = f' class="{lang}"' if lang else ""
                html_lines.append(f"<pre><code{lang_attr}>")
                in_code_block = True
            continue

        if in_code_block:
            html_lines.append(_escape_html(line))
            continue

        # Headings
        heading_match = re.match(r"^(#{1,6})\s+(.*)", line)
        if heading_match:
            if in_list:
                html_lines.append("</ul>")
                in_list = False
            level = len(heading_match.group(1))
            content = _inline_format(heading_match.group(2))
            font_sizes = {1: 28, 2: 24, 3: 20, 4: 18, 5: 16, 6: 14}
            font_size = font_sizes.get(level, 14)
            html_lines.append(
                f'<p style="font-size:{font_size}px;font-weight:bold;margin:12px 0 6px 0;">{content}</p>'
            )
            continue

        # Horizontal rule
        if re.match(r"^(-{3,}|\*{3,}|_{3,})$", line.strip()):
            if in_list:
                html_lines.append("</ul>")
                in_list = False
            html_lines.append('<hr style="border:none;border-top:1px solid #3F3F46;margin:12px 0;">')
            continue

        # Unordered list items
        list_match = re.match(r"^[\s]*[-*+]\s+(.*)", line)
        if list_match:
            if not in_list:
                html_lines.append('<ul style="margin:6px 0;padding-left:24px;">')
                in_list = True
            content = _inline_format(list_match.group(1))
            html_lines.append(f"<li>{content}</li>")
            continue
        elif in_list and line.strip() == "":
            html_lines.append("</ul>")
            in_list = False
            html_lines.append("<br>")
            continue
        elif in_list:
            html_lines.append("</ul>")
            in_list = False

        # Empty lines
        if line.strip() == "":
            html_lines.append("<br>")
            continue

        # Regular paragraph text
        content = _inline_format(_escape_html(line))
        html_lines.append(f'<p style="margin:4px 0;">{content}</p>')

    if in_list:
        html_lines.append("</ul>")
    if in_code_block:
        html_lines.append("</code></pre>")

    return "".join(html_lines)


def _escape_html(text: str) -> str:
    """Escape HTML special characters."""
    text = text.replace("&", "&amp;")
    text = text.replace("<", "&lt;")
    text = text.replace(">", "&gt;")
    return text


def _inline_format(text: str) -> str:
    """Apply inline markdown formatting (bold, italic, code, strikethrough)."""
    # Inline code (must be processed first to avoid conflicts)
    text = re.sub(r"`([^`]+)`", r'<code style="background-color:#3F3F46;padding:2px 6px;border-radius:4px;font-family:monospace;">\1</code>', text)

    # Bold italic (*** or ___)
    text = re.sub(r"\*\*\*(.+?)\*\*\*", r"<b><i>\1</i></b>", text)
    text = re.sub(r"___(.+?)___", r"<b><i>\1</i></b>", text)

    # Bold (** or __)
    text = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", text)
    text = re.sub(r"__(.+?)__", r"<b>\1</b>", text)

    # Italic (* or _)
    text = re.sub(r"\*(.+?)\*", r"<i>\1</i>", text)
    text = re.sub(r"(?<!\w)_(.+?)_(?!\w)", r"<i>\1</i>", text)

    # Strikethrough (~~)
    text = re.sub(r"~~(.+?)~~", r"<s>\1</s>", text)

    return text
