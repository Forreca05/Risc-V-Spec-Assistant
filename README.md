# RISC-V Spec Assistant

A question-answering assistant for the official [RISC-V ISA Manual](https://github.com/riscv/riscv-isa-manual) (Volume I, Unprivileged, and Volume II, Privileged). Every answer cites the manual section or normative rule it comes from. The assistant answers in English and Portuguese, and declines to answer when the manual does not cover the question.

Built from scratch as a learning project on retrieval-augmented generation (RAG), without RAG frameworks.

> **Status:** early development. The parser reads both volumes into sections; embeddings and retrieval are next.

## Corpus

The assistant reads the AsciiDoc source of the manual, not the PDF, because the source keeps the section structure, the tables as text and the normative rule anchors (`norm:` ids).

The manual changes almost every day, so the corpus is pinned to one commit. This keeps results reproducible and evaluations comparable:

| | |
|---|---|
| Repository | `riscv/riscv-isa-manual` |
| Commit | `eb062f1c1a1bbfcb1fc347c08b783c11b20af7a3` |
| Date | 2026-12-18 (draft from `main`, not a ratified release) |

## Setup

Requires Python 3.13 and git.

```bash
git clone https://github.com/forreca05/riscv-spec-assistant.git
cd riscv-spec-assistant

python3 -m venv .venv
source .venv/bin/activate

# Corpus: the RISC-V ISA Manual at the pinned commit
git clone https://github.com/riscv/riscv-isa-manual.git data/riscv-isa-manual
git -C data/riscv-isa-manual checkout eb062f1c1a1bbfcb1fc347c08b783c11b20af7a3
```

## License

The RISC-V ISA Manual is licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) by RISC-V International. It is not redistributed in this repository.
