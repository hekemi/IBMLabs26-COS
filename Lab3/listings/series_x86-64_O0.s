	.file	"series_core.c"
	.intel_syntax noprefix
# GNU C17 (Ubuntu 13.3.0-6ubuntu2~24.04.1) version 13.3.0 (x86_64-linux-gnu)
#	compiled by GNU C version 13.3.0, GMP version 6.3.0, MPFR version 4.2.1, MPC version 1.3.1, isl version isl-0.26-GMP

# GGC heuristics: --param ggc-min-expand=100 --param ggc-min-heapsize=131072
# options passed: -m64 -masm=intel -mtune=generic -march=x86-64 -O0 -fasynchronous-unwind-tables -fstack-protector-strong -fstack-clash-protection -fcf-protection
	.text
	.globl	logarithm_series_core
	.type	logarithm_series_core, @function
logarithm_series_core:
.LFB0:
	.cfi_startproc
	endbr64	
	push	rbp	#
	.cfi_def_cfa_offset 16
	.cfi_offset 6, -16
	mov	rbp, rsp	#,
	.cfi_def_cfa_register 6
	movsd	QWORD PTR -40[rbp], xmm0	# x, x
	mov	DWORD PTR -44[rbp], edi	# n, n
# /home/hekemi/IBMLabs26/IBMLabs26-COS/Lab3/build/series_core.c:4:     double term = x;
	movsd	xmm0, QWORD PTR -40[rbp]	# tmp90, x
	movsd	QWORD PTR -16[rbp], xmm0	# term, tmp90
# /home/hekemi/IBMLabs26/IBMLabs26-COS/Lab3/build/series_core.c:5:     double result = 0.0;
	pxor	xmm0, xmm0	# tmp91
	movsd	QWORD PTR -8[rbp], xmm0	# result, tmp91
# /home/hekemi/IBMLabs26/IBMLabs26-COS/Lab3/build/series_core.c:6:     for (k = 1; k <= n; ++k) {
	mov	DWORD PTR -20[rbp], 1	# k,
# /home/hekemi/IBMLabs26/IBMLabs26-COS/Lab3/build/series_core.c:6:     for (k = 1; k <= n; ++k) {
	jmp	.L2	#
.L3:
# /home/hekemi/IBMLabs26/IBMLabs26-COS/Lab3/build/series_core.c:7:         result += term;
	movsd	xmm0, QWORD PTR -8[rbp]	# tmp93, result
	addsd	xmm0, QWORD PTR -16[rbp]	# tmp92, term
	movsd	QWORD PTR -8[rbp], xmm0	# result, tmp92
# /home/hekemi/IBMLabs26/IBMLabs26-COS/Lab3/build/series_core.c:8:         term *= -x * k / (k + 1);
	movsd	xmm0, QWORD PTR -40[rbp]	# tmp94, x
	movq	xmm1, QWORD PTR .LC1[rip]	# tmp95,
	xorpd	xmm1, xmm0	# _1, tmp94
# /home/hekemi/IBMLabs26/IBMLabs26-COS/Lab3/build/series_core.c:8:         term *= -x * k / (k + 1);
	pxor	xmm0, xmm0	# _2
	cvtsi2sd	xmm0, DWORD PTR -20[rbp]	# _2, k
	mulsd	xmm0, xmm1	# _3, _1
# /home/hekemi/IBMLabs26/IBMLabs26-COS/Lab3/build/series_core.c:8:         term *= -x * k / (k + 1);
	mov	eax, DWORD PTR -20[rbp]	# tmp96, k
	add	eax, 1	# _4,
# /home/hekemi/IBMLabs26/IBMLabs26-COS/Lab3/build/series_core.c:8:         term *= -x * k / (k + 1);
	pxor	xmm1, xmm1	# _5
	cvtsi2sd	xmm1, eax	# _5, _4
	divsd	xmm0, xmm1	# _6, _5
# /home/hekemi/IBMLabs26/IBMLabs26-COS/Lab3/build/series_core.c:8:         term *= -x * k / (k + 1);
	movsd	xmm1, QWORD PTR -16[rbp]	# tmp98, term
	mulsd	xmm0, xmm1	# tmp97, tmp98
	movsd	QWORD PTR -16[rbp], xmm0	# term, tmp97
# /home/hekemi/IBMLabs26/IBMLabs26-COS/Lab3/build/series_core.c:6:     for (k = 1; k <= n; ++k) {
	add	DWORD PTR -20[rbp], 1	# k,
.L2:
# /home/hekemi/IBMLabs26/IBMLabs26-COS/Lab3/build/series_core.c:6:     for (k = 1; k <= n; ++k) {
	mov	eax, DWORD PTR -20[rbp]	# tmp99, k
	cmp	eax, DWORD PTR -44[rbp]	# tmp99, n
	jle	.L3	#,
# /home/hekemi/IBMLabs26/IBMLabs26-COS/Lab3/build/series_core.c:10:     return result;
	movsd	xmm0, QWORD PTR -8[rbp]	# _15, result
# /home/hekemi/IBMLabs26/IBMLabs26-COS/Lab3/build/series_core.c:11: }
	pop	rbp	#
	.cfi_def_cfa 7, 8
	ret	
	.cfi_endproc
.LFE0:
	.size	logarithm_series_core, .-logarithm_series_core
	.section	.rodata
	.align 16
.LC1:
	.long	0
	.long	-2147483648
	.long	0
	.long	0
	.ident	"GCC: (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0"
	.section	.note.GNU-stack,"",@progbits
	.section	.note.gnu.property,"a"
	.align 8
	.long	1f - 0f
	.long	4f - 1f
	.long	5
0:
	.string	"GNU"
1:
	.align 8
	.long	0xc0000002
	.long	3f - 2f
2:
	.long	0x3
3:
	.align 8
4:
