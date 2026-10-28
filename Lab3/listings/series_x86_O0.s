	.file	"series_core.c"
	.intel_syntax noprefix
# GNU C17 (Ubuntu 13.3.0-6ubuntu2~24.04.1) version 13.3.0 (x86_64-linux-gnu)
#	compiled by GNU C version 13.3.0, GMP version 6.3.0, MPFR version 4.2.1, MPC version 1.3.1, isl version isl-0.26-GMP

# GGC heuristics: --param ggc-min-expand=100 --param ggc-min-heapsize=131072
# options passed: -m32 -masm=intel -mtune=generic -march=i686 -O0 -fasynchronous-unwind-tables -fstack-protector-strong -fstack-clash-protection
	.text
	.globl	logarithm_series_core
	.type	logarithm_series_core, @function
logarithm_series_core:
.LFB0:
	.cfi_startproc
	push	ebp	#
	.cfi_def_cfa_offset 8
	.cfi_offset 5, -8
	mov	ebp, esp	#,
	.cfi_def_cfa_register 5
	sub	esp, 48	#,
	call	__x86.get_pc_thunk.ax	#
	add	eax, OFFSET FLAT:_GLOBAL_OFFSET_TABLE_	# tmp82,
	mov	edx, DWORD PTR 8[ebp]	# tmp91, x
	mov	DWORD PTR -40[ebp], edx	# x, tmp91
	mov	edx, DWORD PTR 12[ebp]	# tmp92, x
	mov	DWORD PTR -36[ebp], edx	# x, tmp92
# /home/hekemi/IBMLabs26/IBMLabs26-COS/Lab3/build/series_core.c:4:     double term = x;
	fld	QWORD PTR -40[ebp]	# x
	fstp	QWORD PTR -16[ebp]	# term
# /home/hekemi/IBMLabs26/IBMLabs26-COS/Lab3/build/series_core.c:5:     double result = 0.0;
	fldz	
	fstp	QWORD PTR -8[ebp]	# result
# /home/hekemi/IBMLabs26/IBMLabs26-COS/Lab3/build/series_core.c:6:     for (k = 1; k <= n; ++k) {
	mov	DWORD PTR -20[ebp], 1	# k,
# /home/hekemi/IBMLabs26/IBMLabs26-COS/Lab3/build/series_core.c:6:     for (k = 1; k <= n; ++k) {
	jmp	.L2	#
.L3:
# /home/hekemi/IBMLabs26/IBMLabs26-COS/Lab3/build/series_core.c:7:         result += term;
	fld	QWORD PTR -8[ebp]	# result
	fadd	QWORD PTR -16[ebp]	# term
	fstp	QWORD PTR -8[ebp]	# result
# /home/hekemi/IBMLabs26/IBMLabs26-COS/Lab3/build/series_core.c:8:         term *= -x * k / (k + 1);
	fld	QWORD PTR -40[ebp]	# x
	fchs	
# /home/hekemi/IBMLabs26/IBMLabs26-COS/Lab3/build/series_core.c:8:         term *= -x * k / (k + 1);
	fild	DWORD PTR -20[ebp]	# k
	fmulp	st(1), st	#,
# /home/hekemi/IBMLabs26/IBMLabs26-COS/Lab3/build/series_core.c:8:         term *= -x * k / (k + 1);
	mov	eax, DWORD PTR -20[ebp]	# tmp98, k
	add	eax, 1	# _4,
# /home/hekemi/IBMLabs26/IBMLabs26-COS/Lab3/build/series_core.c:8:         term *= -x * k / (k + 1);
	mov	DWORD PTR -44[ebp], eax	# %sfp, _4
	fild	DWORD PTR -44[ebp]	# %sfp
	fdivp	st(1), st	#,
# /home/hekemi/IBMLabs26/IBMLabs26-COS/Lab3/build/series_core.c:8:         term *= -x * k / (k + 1);
	fld	QWORD PTR -16[ebp]	# term
	fmulp	st(1), st	#,
	fstp	QWORD PTR -16[ebp]	# term
# /home/hekemi/IBMLabs26/IBMLabs26-COS/Lab3/build/series_core.c:6:     for (k = 1; k <= n; ++k) {
	add	DWORD PTR -20[ebp], 1	# k,
.L2:
# /home/hekemi/IBMLabs26/IBMLabs26-COS/Lab3/build/series_core.c:6:     for (k = 1; k <= n; ++k) {
	mov	eax, DWORD PTR -20[ebp]	# tmp101, k
	cmp	eax, DWORD PTR 16[ebp]	# tmp101, n
	jle	.L3	#,
# /home/hekemi/IBMLabs26/IBMLabs26-COS/Lab3/build/series_core.c:10:     return result;
	fld	QWORD PTR -8[ebp]	# result
# /home/hekemi/IBMLabs26/IBMLabs26-COS/Lab3/build/series_core.c:11: }
	leave	
	.cfi_restore 5
	.cfi_def_cfa 4, 4
	ret	
	.cfi_endproc
.LFE0:
	.size	logarithm_series_core, .-logarithm_series_core
	.section	.text.__x86.get_pc_thunk.ax,"axG",@progbits,__x86.get_pc_thunk.ax,comdat
	.globl	__x86.get_pc_thunk.ax
	.hidden	__x86.get_pc_thunk.ax
	.type	__x86.get_pc_thunk.ax, @function
__x86.get_pc_thunk.ax:
.LFB1:
	.cfi_startproc
	mov	eax, DWORD PTR [esp]	#,
	ret
	.cfi_endproc
.LFE1:
	.ident	"GCC: (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0"
	.section	.note.GNU-stack,"",@progbits
