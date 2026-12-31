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
Devolve a lista de ids `norm:` que há no texto da secção, com o regex `\[[\[#](norm:[\w-]+)`.
**Porquê um regex:** os ids estão espalhados pelo texto e são todos diferentes. Só se conhece a **forma**: `norm:` seguido de letras, algarismos, `_` ou `-`.
**Porquê o `-`:** o `\w` não o inclui, e um id com hífen ficava cortado a meio sem dar erro.
**Porquê o `\[[\[#]` antes do id:** só `[#norm:` e `[[norm:` **definem** uma regra. `<<norm:...>>` só a menciona, e contá-la dava citações para a secção errada. Saíram 94 menções e ficaram 3105 ids.
**Porquê os parênteses:** com um grupo, o `re.findall` devolve só o que está lá dentro. O `[#` serve para encontrar, mas não fica no id.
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

### `replace_norm`
Limpa as marcas das regras normativas. `[[norm:abc]]` desaparece toda, e `[#norm:abc]#texto#` passa a `texto`.
**Porquê:** as marcas são ruído para a pesquisa e para o LLM. Os ids não se perdem, porque o `find_norm_ids` lê o texto original.
**Porquê `""` numa e `\1` na outra:** a primeira é só uma etiqueta. A segunda envolve o texto da regra, e com `""` apagava-se a própria regra.
**Porquê `([^#]+)` e não `(.+)`:** o texto acaba no `#` e muitas vezes ocupa várias linhas. O `.` pára no fim da linha, o `[^#]` não.
**Porque é que a marca sozinha (`[#norm:abc]` sem `#texto#`) fica em último:** esse padrão também encaixa no início de `[#norm:abc]#texto#`. Se corresse primeiro, tirava a marca e deixava os `#` perdidos no texto.

### `replace_xref`
Limpa as referências cruzadas: `<<ppo, Preserved Program Order>>` passa a `Preserved Program Order` e `<<nanboxing>>` a `nanboxing`.
**Porquê ficar com o id quando não há texto:** sem ele, a frase ficava "see ." e perdia-se a pista. O ideal seria o título da secção, mas para isso é preciso conhecer todas as âncoras antes.
**Porquê o `\w` logo a seguir ao `<<`:** o manual tem shifts (`X(rs1) << 1`) e mudanças de página (`<<<`). Nas referências, o id vem colado ao `<<`; nos shifts costuma haver um espaço.
**Porquê o `\n` e o `>` em `[^<>,\n]`:** o id não muda de linha. Sem isto, um `(index<<2)` podia ir até ao `>>` de outra linha e apagar tudo pelo meio.
**Porquê o `#?`:** algumas escrevem-se `<<#insns-ld>>`.

### `clean_text`
Junta todas as limpezas numa só função.
**Porquê:** o texto é limpo em três sítios. Assim, cada macro nova só se acrescenta aqui.
**Porque é que os `norm_ids` usam o texto original:** a limpeza é para quem lê, e os ids tiram-se do texto tal como está no manual.

### `read_lines` e os `include::`
Lê um ficheiro e devolve uma lista de linhas, cada uma como `(ficheiro, número, linha)`. Quando encontra `include::zilsd.adoc[]`, põe nesse sítio as linhas do `zilsd.adoc`.
**Porquê:** o manual está espalhado por muitos ficheiros. Sem seguir os includes, só se lia um.
**Porquê separada do ciclo:** o ciclo só cria secções. Recebe uma lista de linhas e não precisa de saber de quantos ficheiros vieram.
**Como:** a função chama-se a si própria (recursão), por isso os includes dentro de includes resolvem-se sem mais código.
**Porquê juntar a pasta (`os.path.join`):** o include só diz `zilsd.adoc`, e esse nome é relativo à pasta de quem o inclui.
**Porque é que os `.edn` ficam como linhas normais:** são os encodings, e vão ser convertidos em texto mais tarde.

### Os dois volumes
O ciclo percorre `read_lines(file_path) + read_lines(file_path_priv)`: as linhas do Volume I seguidas das do Volume II.
**Porque é que o `path` muda de volume sozinho:** o título do volume tem um só `=`, por isso `path[:level - 1]` é `path[:0]`, uma lista vazia. O caminho antigo sai todo.

### `start_file`
Guarda o ficheiro onde a secção **começou**, tal como o `start_line` guarda a linha.
**Porquê não usar o `file_path`:** é sempre o ficheiro por onde o parser começou. O Zilsd ficava com `zi.adoc`, linha 2, que é outra secção.
**Porquê não usar logo o `source`:** uma secção só é guardada quando aparece o título seguinte, e nesse momento o `source` já é o ficheiro da secção nova.

### Saltar as secções sem texto
Só se guarda a secção se `section["text"].strip()` não for vazio. Saíram 23, e ficaram 1026.
**Porquê:** são títulos que só agrupam outros. Não respondem a nada e podiam ocupar o lugar de uma secção útil nos resultados. O título não se perde, porque continua no `path` das filhas.
**Porquê o `strip()`:** o texto "vazio" costuma ser `"\n"`, que não é igual a `""`.
**Porque é que só o `append` está dentro do `if`:** as linhas a seguir preparam a secção seguinte e têm de correr sempre.

### A `section` depois do ciclo
Uma secção só fecha quando aparece outro título, e depois da última não há nenhum. Sem isto, perdia-se a última secção.

## Embeddings e índice (`src/index.py`)

### O que é um embedding
Um modelo transforma um texto num vetor de 1024 números. Textos com significado parecido ficam com vetores próximos, mesmo em línguas diferentes.
**O que se viu na experiência (`experiments/similarity.py`):** a mesma pergunta em inglês e em português deu 0.949. A pergunta em inglês com a frase do manual deu 0.675, e em português 0.633.

### Normalizar e o `@`
Normalizar é dividir o vetor pelo seu comprimento, para ficar com comprimento 1.
**Porquê:** assim o cosseno do ângulo entre dois vetores é só o produto interno, `a @ b`: multiplicar número a número e somar.

### `build_text`
Junta o `path` ao `text` antes de calcular o vetor.
**Porquê:** há secções que nunca dizem de que extensão falam, só o título de cima é que diz. E há títulos repetidos (8 secções chamam-se `Introduction`).
**Porque é que os outros campos ficam de fora:** `file`, `line`, `anchor` e `norm_ids` servem para citar, não dizem do que a secção fala.

### `batch_size=1`
O modelo trata um texto de cada vez.
**Porquê:** num grupo, os textos são todos esticados até ao tamanho do maior. Com um prefácio de 8864 tokens no meio, a memória esgotou-se.

### `max_seq_length = 1024`
O modelo só lê os primeiros 1024 tokens de cada texto. Não tem nada a ver com os 1024 números do vetor.
**Porquê:** os textos compridos são muito pesados para o CPU.
**O que se perde:** até 150 secções ficam cortadas, e o fim delas não entra no vetor. Rever na Fase 3, ao partir as secções grandes.

### Guardar em `data/vectors.npy`
Indexar as 1026 secções demorou 29 minutos, por isso faz-se uma vez e guarda-se.
**Porque começa lento e acaba rápido:** a biblioteca trata primeiro os textos mais compridos. No fim, devolve os vetores pela ordem original.
**Regra:** a linha 7 dos vetores é a `sections[7]`, e só a ordem os liga. Se o `parser.py` voltar a correr, é preciso refazer os vetores, senão as citações ficam erradas sem dar erro.

## Pesquisa (`src/search.py`)

### Como funciona
A pergunta passa pelo mesmo modelo que as secções, e `vectors @ question_vector` dá uma pontuação por secção. O `argsort` ordena da menor para a maior e devolve **posições**, não pontuações. Por isso se inverte com `[::-1]` e se ficam as 5 primeiras.
**Porquê posições:** é a posição que liga o vetor à secção (`sections[position]`).

### A verificação do `shape`
Se o número de vetores for diferente do número de secções, o programa pára.
**O que não apanha:** se o parser mudar os textos mas o número de secções ficar igual, passa sem erro.

### A função `search(question, k)`
Dentro da função fica só o que depende da pergunta. O modelo, as secções e os vetores ficam fora.
**Porquê:** carregar o modelo demora vários segundos, e assim só acontece uma vez.
**Devolve em vez de imprimir:** cada resultado é `{"score": ..., "section": ...}`, com os dados em bruto. Quem chama decide o que fazer com eles: mostrar no ecrã ou dar ao LLM.

### `if __name__ == "__main__":`
O Python corre o ficheiro todo quando o importa. O `__name__` vale `"__main__"` se o ficheiro for corrido diretamente, e `"search"` se for importado.
**Porquê:** sem isto, quem fizesse `from search import search` ficava preso no `while True` à espera de uma pergunta.

### O que se viu em 8 perguntas (2026-12-31)
Isto é só uma primeira impressão, não é avaliação.
- **Correu bem:** `csrrw` (em inglês e em português), divisão por zero em português, Sv39 e `fence.i` tiveram a secção certa em primeiro.
- **Falhou:** em "What is the MPP field in mstatus?", a secção que define o campo ficou em 13.º. O manual escreve `__x__PP`, e não `MPP`. Procurar pela palavra exata também não a encontrava. Boa pergunta para a avaliação.
- **A pontuação não chega para recusar:** uma pergunta sobre pizza deu 0.295, mas uma sobre o Cortex-M4, que também não está no manual, deu 0.507. É quase o mesmo que o 0.525 do `csrrw`, que está certo.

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
- **`extend` e `append`:** o `extend` junta os elementos de uma lista um a um, o `append` metia a lista inteira como um só elemento.
- **No regex, `[` e `]` a sério escrevem-se `\[` e `\]`**, porque sozinhos abrem uma lista de caracteres.
- **O `^` tem dois significados no regex:** dentro de `[...]` é "exceto"; fora é o início do texto. `(^#)` não é o mesmo que `([^#]+)`.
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
- [x] Marcas das regras no texto (`[#norm:...]#...#` e `[[norm:...]]`)
- [x] Marcas `[#norm:...]` sozinhas numa linha, sem `#texto#` (8)
- [ ] `&#60;` e `&#62;` dentro de uma regra (`vmv-nr-r_op`): o `#` do símbolo corta o texto cedo demais. Trocar os símbolos **antes** do `replace_norm`
- [x] Referências cruzadas (`<<id>>` e `<<id, texto>>`)
- [ ] Melhoria: trocar `<<id>>` pelo título da secção, em vez do id. Medir na avaliação se ajuda
- [x] Saltar as secções sem texto (1026 secções)
- [x] `norm_ids`: não contar as regras que a secção só menciona (`<<norm:...>>`)
- [ ] Os exemplos de código do vetorial (`include::example/*.s`) não são lidos: a secção só fica com a linha do include
- [ ] Comentários `//` (43 estão dentro de blocos de código e não se podem apagar), símbolos como `{nbsp}` e `{ge}`, e `<<<`
- [ ] Encodings (`[wavedrom]`) em texto
- [ ] Secções com mais de 1024 tokens ficam cortadas no índice: parti-las na Fase 3 e medir
- [x] Não rebentar quando o ficheiro começa por um título (`text_lines[-1]` com a lista vazia)
- [x] Seguir os `include::`
- [x] Usar o `source` para o campo `file` de cada secção
- [x] Correr o parser nos dois volumes completos (1049 secções)

Verificado neste commit do manual: não há nenhum "título" falso dentro de blocos, por isso não é preciso tratar esse caso. Rever se o commit mudar.
