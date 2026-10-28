	.file	"series_core.c"
	.intel_syntax noprefix
# GNU C17 (Ubuntu 13.3.0-6ubuntu2~24.04.1) version 13.3.0 (x86_64-linux-gnu)
#	compiled by GNU C version 13.3.0, GMP version 6.3.0, MPFR version 4.2.1, MPC version 1.3.1, isl version isl-0.26-GMP

# GGC heuristics: --param ggc-min-expand=100 --param ggc-min-heapsize=131072
# options passed: -m64 -masm=intel -mtune=generic -march=x86-64 -O3 -fasynchronous-unwind-tables -fstack-protector-strong -fstack-clash-protection -fcf-protection
	.text
	.p2align 4
	.globl	logarithm_series_core
	.type	logarithm_series_core, @function
logarithm_series_core:
.LFB0:
	.cfi_startproc
	endbr64	
# /home/hekemi/IBMLabs26/IBMLabs26-COS/Lab3/build/series_core.c:6:     for (k = 1; k <= n; ++k) {
	test	edi, edi	# n
	jle	.L4	#,
# /home/hekemi/IBMLabs26/IBMLabs26-COS/Lab3/build/series_core.c:6:     for (k = 1; k <= n; ++k) {
	mov	eax, 1	# k,
	pxor	xmm2, xmm2	# tmp99
# /home/hekemi/IBMLabs26/IBMLabs26-COS/Lab3/build/series_core.c:8:         term *= -x * k / (k + 1);
	movapd	xmm4, xmm0	# _22, x
	add	edi, 1	# _25,
	cvtsi2sd	xmm2, eax	# tmp99, k
	xorpd	xmm4, XMMWORD PTR .LC1[rip]	# _22,
# /home/hekemi/IBMLabs26/IBMLabs26-COS/Lab3/build/series_core.c:5:     double result = 0.0;
	pxor	xmm3, xmm3	# <retval>
	.p2align 4,,10
	.p2align 3
.L3:
# /home/hekemi/IBMLabs26/IBMLabs26-COS/Lab3/build/series_core.c:8:         term *= -x * k / (k + 1);
	mulsd	xmm2, xmm4	# tmp99, _22
# /home/hekemi/IBMLabs26/IBMLabs26-COS/Lab3/build/series_core.c:8:         term *= -x * k / (k + 1);
	add	eax, 1	# k,
# /home/hekemi/IBMLabs26/IBMLabs26-COS/Lab3/build/series_core.c:7:         result += term;
	addsd	xmm3, xmm0	# <retval>, x
# /home/hekemi/IBMLabs26/IBMLabs26-COS/Lab3/build/series_core.c:8:         term *= -x * k / (k + 1);
	movapd	xmm1, xmm2	# _3, tmp99
# /home/hekemi/IBMLabs26/IBMLabs26-COS/Lab3/build/series_core.c:8:         term *= -x * k / (k + 1);
	pxor	xmm2, xmm2	# tmp99
	cvtsi2sd	xmm2, eax	# tmp99, k
	divsd	xmm1, xmm2	# tmp97, tmp99
# /home/hekemi/IBMLabs26/IBMLabs26-COS/Lab3/build/series_core.c:8:         term *= -x * k / (k + 1);
	mulsd	xmm0, xmm1	# x, tmp97
# /home/hekemi/IBMLabs26/IBMLabs26-COS/Lab3/build/series_core.c:6:     for (k = 1; k <= n; ++k) {
	cmp	eax, edi	# k, _25
	jne	.L3	#,
# /home/hekemi/IBMLabs26/IBMLabs26-COS/Lab3/build/series_core.c:11: }
	movapd	xmm0, xmm3	#, <retval>
	ret	
	.p2align 4,,10
	.p2align 3
.L4:
# /home/hekemi/IBMLabs26/IBMLabs26-COS/Lab3/build/series_core.c:5:     double result = 0.0;
	pxor	xmm3, xmm3	# <retval>
# /home/hekemi/IBMLabs26/IBMLabs26-COS/Lab3/build/series_core.c:11: }
	movapd	xmm0, xmm3	#, <retval>
	ret	
	.cfi_endproc
.LFE0:
	.size	logarithm_series_core, .-logarithm_series_core
	.section	.rodata.cst16,"aM",@progbits,16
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
