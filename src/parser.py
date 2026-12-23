file_path = "data/riscv-isa-manual/src/unpriv/zilsd.adoc"
path = ["Volume I", "Scalar Integer Extensions"]

current_level = 2;

with open(file_path, encoding="utf-8") as f:
    for number, line in enumerate(f, start=1):
        partes = line.rstrip().split(" ", 1)
        if line.startswith("=") and len(partes)> 1:
            level = len(partes[0])
            path = path[:level - 1]
            current_level = level
            title = partes[1]
            path.append(title)
            print(number, path)
