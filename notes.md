{
  "path": ["The RISC-V Instruction Set Manual, Volume I: Unprivileged Architecture", "Scalar Integer Extensions", "Zicsr Extension for Control and Status Register (CSR) Instructions", "CSR Instructions"],
  "file": "src/unpriv/zicsr.adoc",
  "norm_ids": ["norm:csrrw_op"],
  "text": "The csrrw (Atomic Read/Write CSR) instruction atomically swaps values in the CSRs and integer registers. csrrw reads the old value of the CSR, zero-extends the value to XLEN bits, then writes it to integer register rd."
}
