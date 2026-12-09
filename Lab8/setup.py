"""Сборка Cython-расширения для Windows, Linux и WSL."""

import sys

from Cython.Build import cythonize
from setuptools import Extension, setup


# GCC/Clang и MSVC используют разные ключи оптимизации.
if sys.platform == "win32":
    compile_args = ["/O1", "/W4"]
else:
    compile_args = ["-O1", "-Wall"]


setup(
    name="cache-kernel",
    ext_modules=cythonize(
        [
            Extension(
                "cache_kernel",
                ["cache_kernel.pyx"],
                extra_compile_args=compile_args,
            )
        ],
        compiler_directives={"language_level": "3"},
    ),
)
