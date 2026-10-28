	.file	"series_core.c"
	.intel_syntax noprefix
# GNU C17 (Ubuntu 13.3.0-6ubuntu2~24.04.1) version 13.3.0 (x86_64-linux-gnu)
#	compiled by GNU C version 13.3.0, GMP version 6.3.0, MPFR version 4.2.1, MPC version 1.3.1, isl version isl-0.26-GMP

# GGC heuristics: --param ggc-min-expand=100 --param ggc-min-heapsize=131072
# options passed: -m32 -masm=intel -mtune=generic -march=i686 -O3 -fasynchronous-unwind-tables -fstack-protector-strong -fstack-clash-protection
	.text
	.p2align 4
	.globl	logarithm_series_core
	.type	logarithm_series_core, @function
logarithm_series_core:
.LFB0:
	.cfi_startproc
	sub	esp, 12	#,
	.cfi_def_cfa_offset 16
# /home/hekemi/IBMLabs26/IBMLabs26-COS/Lab3/build/series_core.c:2: double logarithm_series_core(double x, int n) {
	mov	edx, DWORD PTR 24[esp]	# n, n
	fld	QWORD PTR 16[esp]	# x
# /home/hekemi/IBMLabs26/IBMLabs26-COS/Lab3/build/series_core.c:6:     for (k = 1; k <= n; ++k) {
	test	edx, edx	# n
	jle	.L4	#,
# /home/hekemi/IBMLabs26/IBMLabs26-COS/Lab3/build/series_core.c:8:         term *= -x * k / (k + 1);
	fld	st(0)	#
# /home/hekemi/IBMLabs26/IBMLabs26-COS/Lab3/build/series_core.c:6:     for (k = 1; k <= n; ++k) {
	mov	eax, 1	# k,
	add	edx, 1	# _25,
# /home/hekemi/IBMLabs26/IBMLabs26-COS/Lab3/build/series_core.c:8:         term *= -x * k / (k + 1);
	fchs	
	mov	DWORD PTR 4[esp], eax	# %sfp, k
# /home/hekemi/IBMLabs26/IBMLabs26-COS/Lab3/build/series_core.c:5:     double result = 0.0;
	fldz	
	fild	DWORD PTR 4[esp]	# %sfp
	fxch	st(1)		#
	jmp	.L3	#
	.p2align 4,,10
	.p2align 3
.L8:
	fxch	st(3)		#
	fxch	st(1)		#
.L3:
# /home/hekemi/IBMLabs26/IBMLabs26-COS/Lab3/build/series_core.c:7:         result += term;
	fadd	st, st(3)	#,
	fxch	st(1)		#
# /home/hekemi/IBMLabs26/IBMLabs26-COS/Lab3/build/series_core.c:8:         term *= -x * k / (k + 1);
	add	eax, 1	# k,
# /home/hekemi/IBMLabs26/IBMLabs26-COS/Lab3/build/series_core.c:8:         term *= -x * k / (k + 1);
	mov	DWORD PTR 4[esp], eax	# %sfp, k
# /home/hekemi/IBMLabs26/IBMLabs26-COS/Lab3/build/series_core.c:8:         term *= -x * k / (k + 1);
	fmul	st, st(2)	#,
# /home/hekemi/IBMLabs26/IBMLabs26-COS/Lab3/build/series_core.c:8:         term *= -x * k / (k + 1);
	fild	DWORD PTR 4[esp]	# %sfp
	fdiv	st(1), st	#,
	fxch	st(4)		#
# /home/hekemi/IBMLabs26/IBMLabs26-COS/Lab3/build/series_core.c:8:         term *= -x * k / (k + 1);
	fmulp	st(1), st	#,
# /home/hekemi/IBMLabs26/IBMLabs26-COS/Lab3/build/series_core.c:6:     for (k = 1; k <= n; ++k) {
	cmp	eax, edx	# k, _25
	jne	.L8	#,
	fstp	st(0)		#
	fstp	st(1)		#
	fstp	st(1)		#
# /home/hekemi/IBMLabs26/IBMLabs26-COS/Lab3/build/series_core.c:11: }
	add	esp, 12	#,
	.cfi_remember_state
	.cfi_def_cfa_offset 4
	ret	
	.p2align 4,,10
	.p2align 3
.L4:
	.cfi_restore_state
	fstp	st(0)		#
# /home/hekemi/IBMLabs26/IBMLabs26-COS/Lab3/build/series_core.c:5:     double result = 0.0;
	fldz	
# /home/hekemi/IBMLabs26/IBMLabs26-COS/Lab3/build/series_core.c:11: }
	add	esp, 12	#,
	.cfi_def_cfa_offset 4
	ret	
	.cfi_endproc
.LFE0:
	.size	logarithm_series_core, .-logarithm_series_core
	.ident	"GCC: (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0"
	.section	.note.GNU-stack,"",@progbits
