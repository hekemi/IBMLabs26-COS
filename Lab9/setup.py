"""Build the Cython kernel as a native Python extension."""
from __future__ import annotations

import sys

from Cython.Build import cythonize
from setuptools import Extension, setup


if sys.platform == "win32":
    compile_arguments = ["/O2"]
else:
    compile_arguments = ["-O3", "-Wall"]


setup(
    name="cache-kernel",
    ext_modules=cythonize(
        [
            Extension(
                "cache_kernel",
                ["cache_kernel.pyx"],
                extra_compile_args=compile_arguments,
            )
        ],
        build_dir="build/cython",
        compiler_directives={
            "language_level": "3",
            "boundscheck": False,
            "wraparound": False,
        },
    ),
)
