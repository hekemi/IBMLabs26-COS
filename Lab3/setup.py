import os

from Cython.Build import cythonize
from setuptools import Extension, setup


setup(
    name="series_kernel",
    ext_modules=cythonize(
        [
            Extension(
                "series_kernel",
                ["series_kernel.pyx"],
                extra_compile_args=[os.environ.get("GCC_OPT_FLAG", "-O2"), "-Wall"],
            )
        ],
        compiler_directives={"language_level": "3"},
    ),
)
