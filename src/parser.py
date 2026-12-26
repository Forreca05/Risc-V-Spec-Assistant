import json
import re
import os

file_path = "data/riscv-isa-manual/src/unpriv/unpriv.adoc"
file_path_priv = "data/riscv-isa-manual/src/priv/priv.adoc"
path = []
text_lines = []
sections = []
anchor = None
start_line = 1
start_file = file_path

current_level = 2;

def clean_anchor(label):
    palavras = label.strip("[#]\n")
    return palavras.split(",")[0]

def upper(text):
    return text.group(1).capitalize()

def find_norm_ids(text):
    return re.findall(r"\[[\[#](norm:[\w-]+)",text)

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

def replace_norm(text):
    text = re.sub(r"\[\[norm:[\w-]+\]\]", "", text)
    text = re.sub(r"\[#norm:[\w-]+\]#([^#]+)#", r"\1", text)
    text = re.sub(r"\[#norm:[\w-]+\]", "", text)
    return text

def replace_xref(text):
    text = re.sub(r"<<#?\w[^<>,\n]*,\s*([^<>]+)>>", r"\1", text)
    text = re.sub(r"<<#?(\w[^<>,\n]*)>>", r"\1", text)
    return text

def clean_text(text):
    text = replace_insn(text)
    text = replace_ext(text)
    text = replace_csr(text)
    text = replace_norm(text)
    text = replace_xref(text)
    return text

def read_lines(file_path):
    lines = []
    with open(file_path, encoding="utf-8") as f:
        for number, line in enumerate(f, start=1):
            if line.startswith("include::"):
                nome = re.findall(r"include::([^\[\s]+)\[", line)[0]
                if (nome.endswith(".adoc")):
                    caminho = os.path.join(os.path.dirname(file_path), nome)
                    lines.extend(read_lines(caminho))
                else:
                    lines.append((file_path, number, line))
            else:
                lines.append((file_path, number, line))
    return lines

for source, number, line in read_lines(file_path) + read_lines(file_path_priv):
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
            "file": start_file, 
            "text": clean_text("".join(text_lines)),
            "anchor": anchor,
            "line": start_line,
            "norm_ids": find_norm_ids("".join(text_lines))
        }
        if section["text"].strip() != "":
            sections.append(section)
        anchor = etiqueta
        start_line = number;
        start_file = source;
        level = len(partes[0])
        path = path[:level - 1]
        current_level = level
        title = clean_text(partes[1])
        text_lines.clear()
        path.append(title)
    else:
        text_lines.append(line)
section = {"path": path, "file": start_file, "text": clean_text("".join(text_lines)), "anchor": anchor, "line": start_line,  "norm_ids": find_norm_ids("".join(text_lines))}
sections.append(section)
with open("data/sections.jsonl", "w", encoding="utf-8") as out:   # "w" = write
    for section in sections:
        out.write(json.dumps(section, ensure_ascii=False) + "\n")    # ensure_ascii e para acentos nao serem escirtos em codigo ascii
