{
  "path": ["The RISC-V Instruction Set Manual, Volume I: Unprivileged Architecture", "Scalar Integer Extensions", "Zicsr Extension for Control and Status Register (CSR) Instructions", "CSR Instructions"],
  "file": "src/unpriv/zicsr.adoc",
  "norm_ids": ["norm:csrrw_op"],
  "text": "The csrrw (Atomic Read/Write CSR) instruction atomically swaps values in the CSRs and integer registers. csrrw reads the old value of the CSR, zero-extends the value to XLEN bits, then writes it to integer register rd."
}


# Diário do parser

O que cada parte do `src/parser.py` faz e, sobretudo, **porquê**.

## A ideia geral

O parser lê um ficheiro do manual e parte-o em **secções** (um título e o texto por baixo dele). Mais tarde, o assistente procura nestas secções e cita a que usou.

Lê uma linha de cada vez:

- **Texto normal:** junta-se a `text_lines`, o "monte" de linhas à espera.
- **Título:** fecha a secção anterior com o que está no monte, esvazia-o e começa uma nova.

Só se sabe que uma secção acabou quando aparece o título seguinte. Quase todas as dificuldades abaixo vêm daqui.

## Os campos de uma secção

| Campo | O que é | Para que serve |
|---|---|---|
| `path` | Caminho de títulos até à secção | Dá contexto: há títulos que se podem repetir, como `Instructions` |
| `file` | Ficheiro de origem | Saber de onde veio |
| `line` | Linha do título | Ir ver o original e confirmar |
| `text` | O texto da secção | É aqui que se vai pesquisar |
| `anchor` | Nome único da secção no manual | Citar e criar links diretos |
| `norm_ids` | Ids das regras normativas | Citar a regra exata |

## Decisões e porquês

### Como se reconhece um título
Começa por `=` e tem texto depois de um espaço (`len(partes) > 1`). O número de `=` é o nível.
**Porquê a segunda condição:** `====` sozinho não é título, é o delimitador de um bloco.

### `path = path[:level - 1]`
Corta o caminho até ao nível acima do título novo, e depois junta-se o título.
**Porquê:** ao passar de um subtítulo para um título mais acima, os antigos têm de sair.

### A etiqueta (âncora)
No manual, a etiqueta vem na linha **antes** do título:

    [#insns-sd,reftext="..."]
    ===== insn:sd[]

**Problema:** quando o parser a lê, ainda não sabe que vem aí um título, e ela vai para o monte da secção anterior. O `ld` ficava com a etiqueta do `sd`, e as citações iriam apontar para o sítio errado.
**Solução:** ao chegar a um título, ver se a última linha do monte é uma etiqueta e, se for, tirá-la com `pop()`.

### Porque se verifica o início e o fim da linha
Uma etiqueta começa por `[[` ou `[#` **e** acaba em `]`.
**Porquê as duas:** `[#norm:...]#LD instructions...` também começa por `[#`, mas é um parágrafo. E tirar sempre a última linha podia apagar texto do manual.

### `if text_lines:`
Só procura a etiqueta se o monte tiver linhas. Uma lista vazia conta como falso.
**Porquê:** alguns ficheiros começam logo por um título, e `text_lines[-1]` numa lista vazia dá erro.
**Porque a verificação da etiqueta está lá dentro:** sem última linha, não há etiqueta para procurar.

### Porque há `anchor` e `etiqueta`
- `anchor`: a da secção que está a **fechar**.
- `etiqueta`: a que se acabou de apanhar, da secção que vai **começar**.

A `anchor` só recebe a `etiqueta` **depois** de guardar a secção antiga. O `start_line` segue a mesma regra.
**Porquê `etiqueta = None` em cada título:** para uma secção sem etiqueta não herdar a de outra.

### `clean_anchor`
Tira os símbolos das pontas e fica com o que está antes da vírgula: `[#insns-ld,reftext="..."]` passa a `insns-ld`.
**Porquê:** só o id serve para links e referências cruzadas.

### `find_norm_ids`
Devolve a lista de ids `norm:` que há no texto da secção, com o regex `norm:[\w-]+`.
**Porquê um regex:** os ids estão espalhados pelo texto e são todos diferentes. Só se conhece a **forma**: `norm:` seguido de letras, algarismos, `_` ou `-`.
**Porquê o `-`:** o `\w` não o inclui, e um id com hífen ficava cortado a meio sem dar erro.
**Para que serve:** citar a regra exata, e mais tarde verificar nas avaliações se a resposta veio do sítio certo.

### `replace_insn`
O manual não escreve os nomes das instruções diretamente, usa macros: `insn:ld[]`. A função troca-as só pelo nome: `ld`.
**Porquê:** as macros são ruído. Quem pergunta escreve `ld`, e tanto a pesquisa como o LLM trabalham melhor com texto normal.
**Como:** `re.sub(r"insn:([^\[\s]+)\[\]", r"\1", text)`. Os parênteses `(...)` guardam o nome, e o `\1` volta a pô-lo no resultado.
**Porquê `[^\[\s]+` e não uma lista do que o nome pode ter:** há nomes como `*w`, `amocas.w/d/q` ou `sd.{rl,aqrl}`, e aparecia sempre mais um caractere. É mais fácil dizer onde o nome **acaba**: num `[` ou num espaço.
**Porquê o `\s`:** sem ele, o regex começava na âncora `[[insn:fence]]`, passava para a linha seguinte e juntava as duas como se fossem um nome só.
**Porquê duas substituições:** a primeira trata das macros sem argumentos (`insn:sd[]` → `sd`) e a segunda das que os têm (`insn:ld[rd,offset(rs1)]` → `ld rd,offset(rs1)`). Cada uma só mexe no que encaixa no seu padrão e deixa o resto igual. Com uma só, ou se perdiam os argumentos, ou ficava um espaço a mais quando não os há.
**Porque é que os argumentos podem ter espaços e o nome não:** existe `insn:flw[rd, offset(x2)]`, por isso o segundo grupo é só `[^\]]+`, sem o `\s`.
**Porque se usa também no título:** os títulos têm macros e vão para o `path`.

### `replace_ext`
Igual à `replace_insn`, mas para extensões: `ext:zilsd[]` passa a `Zilsd` e `ext:a[]` a `A`.
**Porquê a maiúscula:** é assim que o manual publicado as escreve. Sem ela, "the A extension" ficava "the a extension".
**Como:** o `\1` não muda maiúsculas, por isso passa-se uma **função** ao `re.sub`. Ela recebe o que o regex encontrou, e `m.group(1)` é o mesmo que o `\1`.

### `replace_csr`
Limpa as macros dos registos (CSR). Há três formas: só o registo (`csr:mstatus[]` → `mstatus`), só o campo (`csr::[fs]` → `fs`) e as duas juntas (`csr:mstatus[vs]` → `mstatus.vs`).
**Porque é que a forma com registo e campo fica em último:** em `csr::[fs]`, o grupo do nome apanharia o segundo `:` como se fosse o nome, e o resultado era `:.fs`. A linha do campo tem de limpar esses casos primeiro.
**Porque é que o padrão do campo começa em `csr::` e não em `::`:** o `re.sub` só substitui o que o padrão apanha. O que fica de fora continua no texto, e o resultado era `csrfs`.

### `clean_text`
Junta todas as limpezas numa só função.
**Porquê:** o texto é limpo em três sítios. Assim, cada macro nova só se acrescenta aqui.
**Porque é que os `norm_ids` usam o texto original:** a limpeza é para quem lê, e os ids tiram-se do texto tal como está no manual.

### A `section` depois do ciclo
Uma secção só fecha quando aparece outro título, e depois da última não há nenhum. Sem isto, perdia-se a última secção.

## Python que aprendi

- **As linhas de um ficheiro trazem `\n` no fim.** Uma linha vazia é `"\n"`, e não `""`. O `strip()` tira-o.
- **`strip("[#]\n")`** tira esses caracteres das pontas e pára no primeiro que não está na lista.
- **`repr(x)`** mostra os caracteres invisíveis. Bom para depurar.
- **`lista[-1]`** é o último elemento, e **`lista.pop()`** tira-o e devolve-o.
- **As listas são partilhadas, não copiadas.** Se guardar `path` numa secção e depois fizer `path.append(...)`, a secção também muda. `path[:n]` cria uma lista nova.

- **Regex:** `\w` é uma letra, um algarismo ou `_`; `[...]` é um caractere da lista; `+` é um ou mais. `re.findall` devolve uma lista com tudo o que encontrou.
- **`re.sub(padrão, novo, texto)`** substitui o que o padrão encontrar. Devolve um texto novo, não muda o original. Por isso se escreve `text = re.sub(...)`: sem o `text =`, o resultado perdia-se.
- **`\1` e `\2`** são o primeiro e o segundo grupo `(...)` do padrão. O que fica fora dos grupos desaparece do resultado.
- **Uma função sem `return` devolve `None`.**
- **No regex, `[` e `]` a sério escrevem-se `\[` e `\]`**, porque sozinhos abrem uma lista de caracteres.
- **No regex, `[^...]`** é qualquer caractere **exceto** os da lista, e `\s` é um espaço ou uma mudança de linha.
- **O interativo começa vazio:** não conhece as funções do ficheiro. É preciso colá-las lá antes de as testar.
- **Definir uma função não a corre.** Só faz alguma coisa quando é chamada e se usa o que ela devolve.
- **`"text"` é a palavra, `text` é a variável.** Com aspas, a função recebia a palavra "text" e não encontrava nada.

## Por fazer

- [x] Apanhar os ids `norm:` com regex
- [x] Limpar as macros simples de instruções (`insn:ld[]` → `ld`)
- [x] Limpar as extensões (`ext:zilsd[]` → `Zilsd`)
- [x] Limpar o `extlink:` (`ext(?:link)?:` aceita as duas formas; o `?` torna o grupo opcional e o `?:` evita que conte como `group(1)`)
- [x] Limpar as instruções com nomes estranhos (`insn:*w[]` → `*w`)
- [x] Limpar as instruções com argumentos (`insn:ld[rd,offset(rs1)]`)
- [x] Limpar as `csr:` só com registo (`csr:mstatus[]`) ou só com campo (`csr::[fs]`)
- [x] Limpar as `csr:` com registo e campo (`csr:mstatus[vs]` → `mstatus.vs`)
- [x] Extensões com nomes estranhos (`ext:zvl*[]` → `Zvl*`)
- [ ] Macros raras: `qty:8[bits]` (89) e `insnlink:fence[]` (3)
- [ ] Marcas das regras no texto (`[#norm:...]#...#` e `[[norm:...]]`), depois de tirar os ids
- [ ] Referências cruzadas (`<<id>>` e `<<id, texto>>`)
- [ ] Comentários `//`, `{nbsp}` e `<<<`
- [ ] Encodings (`[wavedrom]`) em texto
- [x] Não rebentar quando o ficheiro começa por um título (`text_lines[-1]` com a lista vazia)
- [ ] Seguir os `include::` para ler o manual todo

Verificado neste commit do manual: não há nenhum "título" falso dentro de blocos, por isso não é preciso tratar esse caso. Rever se o commit mudar.
