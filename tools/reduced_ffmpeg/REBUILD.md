# Rebuild and replace the StudioFree OpenCV FFmpeg plugin

Use the FFmpeg and full OpenCV archives in this source directory. They
correspond to the source commits and plugin hash in STUDIOFREE-SOURCE-README.txt.
Extract FFmpeg into a fresh <role>-ffmpeg directory and OpenCV into
<role>-opencv under a common scratch directory. Strip the first directory
level from the OpenCV archive. Use analysis for FFmpeg n4.4.5 and body for n7.1.
The preparation lock binds the original archive hashes.

The validated x64 build used Rtools40 portable MSYS Bash and GNU Make on
Windows, with WinLibs MinGW-w64 GCC 15.2.0 msvcrt/posix r6, binutils
2.46.0.20260210, NASM 2.16.03, CMake 4.2.3 and Ninja 1.13.2. Point ToolBin
to the WinLibs mingw64/bin directory. From Rtools Bash, run:

    bash /path/to/build-ffmpeg.sh analysis /path/to/scratch /path/to/mingw64/bin

Use the MSYS form of the paths above. Then run in PowerShell:

    .\build-opencv.ps1 -Role analysis -WorkRoot <scratch> -ToolBin <mingw64/bin>
    .\build-plugin.ps1 -Role analysis -WorkRoot <scratch> -ToolBin <mingw64/bin>

Use body instead of analysis for the other source set. Keep all three build
steps on the same toolchain. No source modifications are required. The
configure allowlist, OpenCV CMake flags and static FFmpeg link inputs are
recorded in the scripts. The plugin is loaded dynamically by the private
runtimes' unmodified OpenCV Python bindings. The identical source can be
used to build a modified plugin with the same exports and ordinal layout.

To exercise the LGPL replacement route, close StudioFree and copy the AI
runtime to a disposable working location. Replace the corresponding DLL in
Lib/site-packages/cv2 with the rebuilt DLL, keeping the original filename.
Launch Scripts/python.exe from the copy and open a known H.264 MP4 with
cv2.VideoCapture(path, cv2.CAP_FFMPEG). Confirm that getBackendName() reports
FFMPEG and that the first frame reads successfully. Keep the original
managed runtime for authenticated installation and repair. Verification and
repair compare deployed files with the signed release inventory.

The video-only build enables the local file protocol. It does not link
libvpx, libaom, or the optional OpenH264 wrapper. FFmpeg LGPL 2.1-or-later and
OpenCV terms accompany the sources. The license materials for the OpenCV
wheel also describe optional components from upstream configurations.

The linked Windows compiler runtime uses the accompanying GCC license and
Runtime Library Exception. The MinGW-w64 winpthreads notice is supplied
alongside them. OpenCV's matching source includes the zlib terms in
3rdparty/zlib/zlib.h. Preserve these notices with the replacement materials.

Release preparation passes the approved role-specific DLL to
tools/build_portable_ai.py with --reduced-ffmpeg. The builder validates the
original wheel input, repacks its RECORD and refuses a candidate whose hash
differs from the production source lock. The runtime builder also excludes
Pillow's optional native AVIF extension and removes its RECORD entry.
A locally rebuilt binary can differ
in reproducible-build metadata. Any different delivery binary requires review,
new pins and a new component inventory.
