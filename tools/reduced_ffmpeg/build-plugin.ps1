param([Parameter(Mandatory)][ValidateSet('analysis', 'body')] [string]$Role,
      [Parameter(Mandatory)][string]$WorkRoot,
      [Parameter(Mandatory)][string]$ToolBin)
$ErrorActionPreference='Stop'
$root=(Resolve-Path -LiteralPath $WorkRoot).Path.Replace([char]92,[char]47)
$tools=(Resolve-Path -LiteralPath $ToolBin).Path
$env:PATH="$tools;$env:windir\System32;$env:windir"
$leaf=if ($Role -eq 'analysis') {'opencv_videoio_ffmpeg4110_64'} else {'opencv_videoio_ffmpeg500_64'}
& "$tools/cmake.exe" --fresh -S "$root/$Role-opencv/modules/videoio/misc/plugin_ffmpeg" -B "$root/$Role-plugin" -G Ninja '-DCMAKE_C_COMPILER=gcc.exe' '-DCMAKE_CXX_COMPILER=g++.exe' '-DCMAKE_RC_COMPILER=windres.exe' '-DCMAKE_BUILD_TYPE=Release' "-DOpenCV_DIR=$root/$Role-opencv-build" '-DOPENCV_FFMPEG_SKIP_DOWNLOAD=ON' '-DOPENCV_FFMPEG_USE_FIND_PACKAGE=SFProbeFFmpeg' "-DCMAKE_MODULE_PATH=$($PSScriptRoot.Replace([char]92,[char]47))" "-DSF_FFMPEG_DIR=$root/$Role-ffmpeg" '-DOPENCV_PLUGIN_MODULE_PREFIX=' "-DOPENCV_PLUGIN_OUTPUT_NAME_FULL=$leaf" '-DCMAKE_MODULE_LINKER_FLAGS=-static -static-libgcc -static-libstdc++ -Wl,--gc-sections -Wl,-Bsymbolic'
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
& "$tools/cmake.exe" --build "$root/$Role-plugin" --parallel 2 --verbose
exit $LASTEXITCODE
