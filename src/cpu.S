.intel_syntax noprefix
.text
.globl cpu_relax
.type cpu_relax, @function
cpu_relax:
    pause
    ret
.size cpu_relax, .-cpu_relax
