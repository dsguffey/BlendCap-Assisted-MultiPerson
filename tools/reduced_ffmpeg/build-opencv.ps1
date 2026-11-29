param([Parameter(Mandatory)][ValidateSet('analysis', 'body')] [string]$Role,
      [Parameter(Mandatory)][string]$WorkRoot,
      [Parameter(Mandatory)][string]$ToolBin)
$ErrorActionPreference='Stop'
$root=(Resolve-Path -LiteralPath $WorkRoot).Path
$tools=(Resolve-Path -LiteralPath $ToolBin).Path
$env:PATH="$tools;$env:windir\System32;$env:windir"
$flags=@('-DCMAKE_BUILD_TYPE=Release', '-DBUILD_SHARED_LIBS=OFF','-DCPU_DISPATCH=',
 '-DOPENCV_EXTRA_FLAGS=-DCV_EXPORTS= -D_GNU_SOURCE=', '-DWITH_PTHREADS_PF=OFF',
 '-DWITH_IPP=OFF','-DWITH_ADE=OFF','-DWITH_LAPACK=OFF','-DWITH_OPENCL=OFF','-DWITH_DIRECTX=OFF',
 '-DWITH_WIN32UI=OFF','-DWITH_EIGEN=OFF','-DWITH_JPEG=OFF','-DWITH_WEBP=OFF','-DWITH_JASPER=OFF',
 '-DWITH_OPENJPEG=OFF','-DWITH_OPENEXR=OFF','-DWITH_PNG=OFF','-DWITH_TIFF=OFF','-DWITH_FFMPEG=OFF',
 '-DWITH_GSTREAMER=OFF','-DWITH_DSHOW=OFF','-DWITH_MSMF=OFF','-DWITH_1394=OFF','-DWITH_PROTOBUF=OFF',
 '-DWITH_IMGCODEC_HDR=OFF','-DWITH_IMGCODEC_SUNRASTER=OFF','-DWITH_IMGCODEC_PXM=OFF','-DWITH_IMGCODEC_PFM=OFF',
 '-DWITH_ITT=OFF','-DCV_TRACE=OFF','-DBUILD_LIST=core,imgproc,videoio','-DOPENCV_CORE_EXCLUDE_C_API=1',
 '-DBUILD_TESTS=OFF','-DBUILD_PERF_TESTS=OFF','-DBUILD_EXAMPLES=OFF','-DBUILD_opencv_apps=OFF',
 '-DBUILD_JAVA=OFF','-DBUILD_opencv_python3=OFF','-DBUILD_PACKAGE=OFF')
& "$tools/cmake.exe" -S "$root/$Role-opencv" -B "$root/$Role-opencv-build" -G Ninja '-DCMAKE_C_COMPILER=gcc.exe' '-DCMAKE_CXX_COMPILER=g++.exe' '-DCMAKE_RC_COMPILER=windres.exe' @flags
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
& "$tools/cmake.exe" --build "$root/$Role-opencv-build" --target opencv_modules --parallel 4
exit $LASTEXITCODE
