# StudioFree analysis OpenBLAS and libquadmath source

The Windows x64 analysis runtime uses NumPy 1.26.4 and the separately loaded
OpenBLAS DLL below. NumPy's bundled Windows notice identifies the statically
linked libquadmath in this DLL as LGPL 2.1 or later. The archive includes the
OpenBLAS and GCC sources, the original OpenBLAS Windows build recipe, and the
Rtools compiler recipe and patches. The license texts are in
`legal/Third-Party-Notices/payload/analysis/Lib/site-packages/numpy-1.26.4.dist-info/LICENSE.txt`.

## Shipped binary

In the extracted payload, the path under `analysis/Lib/site-packages/numpy.libs/` is
`libopenblas64__v0.3.23-293-gc2f4bdbb-gcc_10_3_0-2bde3a66a51006b2b53eb373ff767a3f.dll`.
Its SHA-256 is `57b87772bf676b5c2d718c79dddc9f039d79ec3319fee1398cc305adff7b69e5`.
The wheel's packaging step gives the DLL this name. Keep the expected filename
and x64 ILP64 interface, including the `64_` symbol suffix, for a replacement.

## Rebuild with a modified libquadmath

1. Extract the official [portable Rtools40 x64 archive](https://github.com/r-windows/rtools-installer/releases/tag/2022-02-06)
   into a disposable directory. Use the February 6, 2022 `rtools40-x86_64.7z`
   release, SHA-256 `a44c6bf6099c5ed18e2feba5dd1fdc4a62a5fd1dc06683e39ca0f0d720af9a6a`.
   Its `usr/bin/bash.exe` runs without installing the toolchain. The `ucrt64`
   compiler is GCC and GFortran 10.3.0 for `x86_64-w64-mingw32`. Extract the
   four supplied source archives under `sf/` in the portable Rtools root.
   Rename the extracted `OpenBLAS-c2f4bdbbb43a1d20a7342f40122e18e573ce436a`
   directory to `ob` before building. A short path avoids the historical
   Windows archiver's path limit in nested LAPACK directories. Start Bash with
   `--noprofile --norc`. The paths below use that shell's `/sf` directory.
2. Make the desired modification in `/sf/gcc-10.3.0/libquadmath/`. The supplied
   Rtools GCC recipe identifies the toolchain and its patches. The libquadmath
   subproject can be built with the existing compiler. Use the explicit `LD`
   path because the old configure script can split a native path at spaces.

   ```bash
   export PATH=/ucrt64/bin:/usr/bin MSYSTEM=UCRT64 LC_ALL=C
   mkdir -p /sf/quadmath-build
   cd /sf/quadmath-build
   LD=/ucrt64/bin/ld /sf/gcc-10.3.0/libquadmath/configure \
     --host=x86_64-w64-mingw32 --enable-static --disable-shared \
     CC=/ucrt64/bin/gcc CFLAGS=-O2
   make -j4
   ```

3. Find the selected archive with `gfortran -print-file-name=libquadmath.a`.
   Confirm it is inside the disposable Rtools copy. Back it up, then put
   `/sf/quadmath-build/.libs/libquadmath.a` at that exact path. The rest of
   the toolchain stays as supplied. Build the OpenBLAS DLL with the flags
   from `tools/build_openblas.sh` in `openblas-libs-f48875d.tar.gz`. Its
   script normally uses Git to derive the suffix. The pinned source archive
   and explicit suffix below allow the build without a Git checkout.

   ```bash
   cd /sf/ob
   export LIBNAMESUFFIX=v0.3.23-293-gc2f4bdbb-gcc_10_3_0
   make -j6 shared BINARY=64 DYNAMIC_ARCH=1 USE_THREAD=1 USE_OPENMP=0 \
     NUM_THREADS=24 NO_WARMUP=1 NO_AFFINITY=1 CONSISTENT_FPCSR=1 \
     BUILD_LAPACK_DEPRECATED=1 TARGET=PRESCOTT BUFFERSIZE=20 \
     LDFLAGS='-lucrt -static -static-libgcc' \
     COMMON_OPT='-O2 -march=x86-64 -mtune=generic -fno-asynchronous-unwind-tables' \
     FCOMMON_OPT='-O2 -march=x86-64 -mtune=generic -fno-asynchronous-unwind-tables -frecursive -ffpe-summary=invalid,zero -fdefault-integer-8' \
     MAX_STACK_ALLOC=2048 INTERFACE64=1 SYMBOLSUFFIX=64_
   ```

4. Verify the modification reached the linked DLL and compare its named
   exports with the shipped DLL. The upstream `test64_.f90` in the recipe
   archive can be built with `gfortran -fdefault-integer-8`, using the
   generated `.dll.a` import library. Run the test executable beside the
   rebuilt DLL and check for `OK`. Put the rebuilt DLL at the wheel filename
   above in a disposable analysis runtime. Keep the vendor copy outside
   `numpy.libs` so NumPy's DLL loader sees only the replacement. In a fresh
   process, check NumPy import, matrix multiplication, a LAPACK solve, and SVD.

StudioFree permits modification and reverse engineering for debugging such
modifications as required by the LGPL for this combined library. To exercise a
replacement in StudioFree, close Blender, back up the original DLL separately,
then replace only that DLL in the active release's analysis runtime. Keep the
original authenticated installer ZIP and payload intact for maintenance.
Replacing the installed library does not change its signed installer copy.
Repair or reinstall restores the vendor DLL. Restore it before asking support
to reproduce an issue against the official runtime.

[GNU LGPL 2.1](https://www.gnu.org/licenses/old-licenses/lgpl-2.1.html) ·
[NumPy 1.26.4 upstream OpenBLAS pin](https://github.com/numpy/numpy/blob/v1.26.4/tools/openblas_support.py) ·
[Pinned Windows build recipe](https://github.com/MacPython/openblas-libs/blob/f48875da78dba1a2cee8f0046fb70a84c1b5ff3b/.github/workflows/build.yml)
