import json
import re

file_path = "data/riscv-isa-manual/src/unpriv/zilsd.adoc"
path = ["Volume I", "Scalar Integer Extensions"]
text_lines = []
sections = []
anchor = None
start_line = 1

current_level = 2;

def clean_anchor(label):
    palavras = label.strip("[#]\n")
    return palavras.split(",")[0]

def upper(text):
    return text.group(1).capitalize()

def find_norm_ids(text):
    return re.findall(r"norm:[\w-]+",text)

def replace_insn(text):
    text = re.sub(r"insn:([^\[\s]+)\[\]", r"\1", text)
    text = re.sub(r"insn:([^\[\s]+)\[([^\]]+)\]", r"\1 \2", text)
    return text

def replace_ext(text):
    return re.sub(r"ext(?:link)?:([^\[\s]+)\[\]", upper , text)

def replace_csr(text):
    text = re.sub(r"csr:([^\[\s]+)\[\]", r"\1", text)
    text = re.sub(r"csr::\[([^\]]+)\]", r"\1", text)
    text = re.sub(r"csr:([^\[\s]+)\[([^\]]+)\]", r"\1.\2", text)
    return text

def clean_text(text):
    text = replace_insn(text)
    text = replace_ext(text)
    text = replace_csr(text)
    return text

with open(file_path, encoding="utf-8") as f:
    for number, line in enumerate(f, start=1):
        partes = line.rstrip().split(" ", 1)
        if line.startswith("=") and len(partes)> 1:
            etiqueta = None
            if text_lines:
                ultima = text_lines[-1].strip()
                if ((ultima.startswith("[#") or ultima.startswith("[[")) and ultima.endswith("]")):
                    etiqueta = text_lines.pop()
                    etiqueta = clean_anchor(etiqueta)
            section = {
                "path": path, 
                "file": file_path, 
                "text": clean_text("".join(text_lines)),
                "anchor": anchor,
                "line": start_line,
                "norm_ids": find_norm_ids("".join(text_lines))
            }
            sections.append(section)
            anchor = etiqueta
            start_line = number;
            level = len(partes[0])
            path = path[:level - 1]
            current_level = level
            title = clean_text(partes[1])
            text_lines.clear()
            path.append(title)
        else:
            text_lines.append(line)
section = {"path": path, "file": file_path, "text": clean_text("".join(text_lines)), "anchor": anchor, "line": start_line,  "norm_ids": find_norm_ids("".join(text_lines))}
sections.append(section)
with open("data/sections.jsonl", "w", encoding="utf-8") as out:   # "w" = write
    for section in sections:
        out.write(json.dumps(section, ensure_ascii=False) + "\n")    # ensure_ascii e para acentos nao serem escirtos em codigo ascii
