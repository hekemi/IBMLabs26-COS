"""Сборка расширения Cython с SIMD-ядром матричного умножения на SSE2."""
import platform
import sys

from Cython.Build import cythonize
import numpy
from setuptools import Extension, setup


if sys.platform == "win32":
    # SSE2 входит в базовый набор инструкций x64. Параметр нужен только
    # для 32-разрядной версии MSVC.
    compile_args = ["/O2"]
    if platform.architecture()[0] == "32bit":
        compile_args.append("/arch:SSE2")
else:
    compile_args = ["-O3", "-msse2"]


setup(
    name="lab7-simd",
    ext_modules=cythonize(
        [
            Extension(
                "simd_kernel",
                ["simd_kernel.pyx"],
                include_dirs=[numpy.get_include()],
                extra_compile_args=compile_args,
            )
        ],
        compiler_directives={"language_level": "3"},
    ),
)
