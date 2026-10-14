import os

from Cython.Build import cythonize
from setuptools import Extension, setup


optimization = os.environ.get("GCC_OPT_FLAG", "-O2")

setup(
    name="simpson_kernel",
    ext_modules=cythonize(
        [
            Extension(
                "compute_kernel",
                ["compute_kernel.pyx"],
                extra_compile_args=[optimization, "-Wall"],
            )
        ],
        compiler_directives={"language_level": "3"},
    ),
)
