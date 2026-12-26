# Fortis Desktop setup script (Windows)
# Usage:  right-click -> Run with PowerShell, or:  powershell -ExecutionPolicy Bypass -File setup.ps1
$ErrorActionPreference = "Stop"

function Invoke-Native {
    param([scriptblock]$Command)
    $prev = $ErrorActionPreference
    $ErrorActionPreference = "Continue"
    try { & $Command } finally { $ErrorActionPreference = $prev }
}

Write-Host ""
Write-Host "  Fortis - Cybersecurity Advisor : setup" -ForegroundColor Cyan
Write-Host "  ----------------------------------------" -ForegroundColor DarkGray

# 1. Python check
$py = $null
$pyArgs = @()
# Prefer wheels-supported Python versions; Python 3.15 is newer than the current
# llama-cpp-python Windows wheel matrix and should not be selected automatically.
foreach ($version in @("3.14", "3.13", "3.12", "3.11")) {
    try {
        & py "-$version" -c "import sys; sys.exit(0 if sys.version_info >= (3, 11) else 1)" 2>$null
        if ($LASTEXITCODE -eq 0) { $py = "py"; $pyArgs = @("-$version"); break }
    } catch {}
}
if (-not $py) {
    foreach ($c in @("python", "py")) {
        try {
            & $c -c "import sys; sys.exit(0 if sys.version_info >= (3, 11) else 1)" 2>$null
            if ($LASTEXITCODE -eq 0) { $py = $c; break }
        } catch {}
    }
}
$LASTEXITCODE = 0
if (-not $py) {
    Write-Host ""
    Write-Host "  [X] Python 3.11+ not found." -ForegroundColor Red
    Write-Host "      Install Python 3.13 or 3.14 from https://www.python.org/downloads/" -ForegroundColor Yellow
    Write-Host "      IMPORTANT: tick 'Add python.exe to PATH' in the installer." -ForegroundColor Yellow
    Read-Host "  Press Enter to exit"
    exit 1
}
Write-Host "  [ok] $(& $py @pyArgs --version)"

# 2. venv
Set-Location $PSScriptRoot
$venvPy = ".\.venv\Scripts\python.exe"
if (Test-Path $venvPy) {
    $venvVersion = & $venvPy -c "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}')" 2>$null
    $targetVersion = & $py @pyArgs -c "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}')" 2>$null
    if ($venvVersion -and $targetVersion -and $venvVersion -ne $targetVersion) {
        Write-Host "  [..] Recreating virtual environment for Python $targetVersion (was $venvVersion)..."
        Remove-Item -Recurse -Force ".venv"
    }
}
if (-not (Test-Path $venvPy)) {
    Write-Host "  [..] Creating virtual environment (one-time)..."
    & $py @pyArgs -m venv .venv
    if ($LASTEXITCODE -ne 0) { Write-Host "  [X] venv creation failed" -ForegroundColor Red; Read-Host "  Press Enter to exit"; exit 1 }
} else {
    Write-Host "  [ok] Virtual environment exists"
}
$venvPy = ".\.venv\Scripts\python.exe"

# 3. dependencies (skipped when already present)
$probe = Invoke-Native { & $venvPy -c "import fastapi, chromadb, fitz, docx, pptx, openpyxl, reportlab, huggingface_hub, uvicorn, multipart, rank_bm25, matplotlib, webview, pytest" 2>$null }
if ($LASTEXITCODE -ne 0) {
    Write-Host "  [..] Installing dependencies (first run only, ~5 min)..."
    & $venvPy -m pip install --disable-pip-version-check -r requirements-dev.txt
    if ($LASTEXITCODE -ne 0) { Write-Host "  [X] Dependency install failed - check internet connection" -ForegroundColor Red; Read-Host "  Press Enter to exit"; exit 1 }
    Write-Host "  [ok] Dependencies installed"
} else {
    Write-Host "  [ok] Dependencies present"
}

# 4. llama-cpp-python. Each install is checked by running a tiny model (engine\check_engine.py):
#    an import alone passes even when the CPU library uses instructions this CPU lacks.
$llamaVersion = "0.3.37"
# CPU-only build with an AVX2 baseline, for CPUs without AVX-512 (most Intel chips since 12th gen).
# Built from source with MSVC; see docs/TROUBLESHOOTING.md Issue 33 for the flags.
$avx2Wheel = "llama_cpp_python-$llamaVersion-py3-none-win_amd64.whl"
$avx2Url = "https://github.com/michaeloluwadamilare/Fortis/releases/download/llama-cpp-avx2-$llamaVersion/$avx2Wheel"
$avx2Sha256 = "684ef226b1200210ecd8ce444d17c7f4a1cc793998352071d43dfa4deb696f9f"
$marker = Join-Path $PSScriptRoot ".llama-cuda-ok"

function Test-Engine {
    # "gpu" / "cpu" when a model runs, "illegal" on an illegal-instruction crash, "fail" otherwise
    $out = Invoke-Native { & $venvPy engine\check_engine.py --gpu 2>$null }
    $code = $LASTEXITCODE
    $LASTEXITCODE = 0
    if ($code -eq 0) { return ("$out".Trim()) }
    if ($code -eq 3) { return "illegal" }
    return "fail"
}

function Remove-Llama {
    Invoke-Native { & $venvPy -m pip uninstall --disable-pip-version-check --yes llama_cpp_python 2>$null } | Out-Null
    # pip leaves files it did not install, such as the DLL backup
    $site = Invoke-Native { & $venvPy -c "import sysconfig; print(sysconfig.get_paths()['purelib'])" 2>$null }
    if ($site) { Remove-Item (Join-Path "$site".Trim() "llama_cpp") -Recurse -Force -ErrorAction SilentlyContinue }
    $LASTEXITCODE = 0
}

function Get-Avx2Wheel {
    $path = Join-Path $env:TEMP $avx2Wheel
    if (-not ((Test-Path $path) -and ((Get-FileHash $path -Algorithm SHA256).Hash -eq $avx2Sha256))) {
        try { Invoke-WebRequest -Uri $avx2Url -OutFile $path -UseBasicParsing } catch { return $null }
    }
    if ((Get-FileHash $path -Algorithm SHA256).Hash -ne $avx2Sha256) {
        Write-Host "       Downloaded AVX2 wheel failed its SHA-256 check - not using it" -ForegroundColor Yellow
        Remove-Item $path -Force -ErrorAction SilentlyContinue
        return $null
    }
    return $path
}

function Repair-CpuLibrary {
    # Swap the installed ggml-cpu.dll for the AVX2 build of the same version; GPU code is untouched.
    $ver = Invoke-Native { & $venvPy -c "import importlib.metadata as m; print(m.version('llama_cpp_python'))" 2>$null }
    $LASTEXITCODE = 0
    if ("$ver".Trim() -ne $llamaVersion) { return $false }
    $whl = Get-Avx2Wheel
    if (-not $whl) { return $false }
    Invoke-Native { & $venvPy -c "import importlib.util, os, shutil, sys, zipfile; lib = os.path.join(os.path.dirname(importlib.util.find_spec('llama_cpp').origin), 'lib'); dll = os.path.join(lib, 'ggml-cpu.dll'); bak = dll + '.prebuilt-bak'; os.path.exists(bak) or shutil.copy2(dll, bak); open(dll, 'wb').write(zipfile.ZipFile(sys.argv[1]).read('llama_cpp/lib/ggml-cpu.dll'))" $whl 2>$null } | Out-Null
    $ok = ($LASTEXITCODE -eq 0)
    $LASTEXITCODE = 0
    return $ok
}

$hasNvidia = $false
try {
    $smi = Get-Command nvidia-smi -ErrorAction SilentlyContinue
    if ($smi) { & nvidia-smi -L | Out-Null; if ($LASTEXITCODE -eq 0) { $hasNvidia = $true } }
} catch {}
$LASTEXITCODE = 0

$engine = Test-Engine
if ($engine -eq "illegal" -and (Repair-CpuLibrary)) { $engine = Test-Engine }
if ($engine -eq "gpu" -or ($engine -eq "cpu" -and -not $hasNvidia)) {
    Write-Host "  [ok] AI engine present ($($engine.ToUpper()))"
} else {
    if ($engine -eq "illegal") { Write-Host "       Installed engine crashes on this CPU (illegal instruction) - reinstalling..." }
    Write-Host "  [..] Installing the local AI engine (llama.cpp $llamaVersion)..."
    Remove-Llama
    $engine = "fail"

    if ($hasNvidia) {
        # cu130 first: cu124 cannot run on RTX 50-series (compute capability 12.0)
        foreach ($cuda in @("cu130", "cu124")) {
            Write-Host "       NVIDIA GPU detected - trying the $cuda wheel..."
            Invoke-Native { & $venvPy -m pip install --disable-pip-version-check --quiet --only-binary :all: "llama-cpp-python==$llamaVersion" --extra-index-url "https://abetlen.github.io/llama-cpp-python/whl/$cuda" } | Out-Null
            $engine = Test-Engine
            if ($engine -eq "illegal") {
                Write-Host "       This CPU has no AVX-512 - fitting the AVX2 CPU library..."
                if (Repair-CpuLibrary) { $engine = Test-Engine }
            }
            if ($engine -eq "gpu") { break }
            Remove-Llama
        }
    }
    if ($engine -ne "gpu") {
        if ($hasNvidia) { Write-Host "       No CUDA wheel runs here - trying the CPU engine..." }
        $whl = Get-Avx2Wheel
        if ($whl) {
            Invoke-Native { & $venvPy -m pip install --disable-pip-version-check --quiet $whl } | Out-Null
            $engine = Test-Engine
        }
        if ($engine -ne "cpu" -and $engine -ne "gpu") {
            Remove-Llama
            Write-Host "       Trying the prebuilt CPU wheel (llama.cpp CPU index)..."
            Invoke-Native { & $venvPy -m pip install --disable-pip-version-check --quiet --only-binary :all: llama-cpp-python --extra-index-url https://abetlen.github.io/llama-cpp-python/whl/cpu } | Out-Null
            $engine = Test-Engine
        }
    }
    if ($engine -eq "gpu" -or $engine -eq "cpu") {
        Write-Host "  [ok] Engine installed ($($engine.ToUpper()))"
    } else {
        Write-Host "  [X] No llama.cpp engine runs on this machine (last check: $engine)." -ForegroundColor Red
        Write-Host "      Options:" -ForegroundColor Yellow
        Write-Host "        1. Check your internet connection and rerun setup." -ForegroundColor Yellow
        Write-Host "        2. Install Visual Studio Build Tools (Desktop development with C++), then run:" -ForegroundColor Yellow
        Write-Host "           .venv\Scripts\python.exe -m pip install llama-cpp-python==$llamaVersion --no-binary llama-cpp-python" -ForegroundColor Yellow
        Write-Host "           (set CMAKE_ARGS=-DGGML_NATIVE=OFF -DGGML_AVX2=ON -DGGML_AVX512=OFF first) and rerun setup." -ForegroundColor Yellow
        Read-Host "  Press Enter to exit"
        exit 1
    }
}
# the app offloads to the GPU only when this marker exists
if ($engine -eq "gpu" -and $hasNvidia) {
    New-Item -ItemType File -Path $marker -Force | Out-Null
} elseif (Test-Path $marker) {
    Remove-Item $marker -Force
}

# 5. offline self-test (fast, no model download)
Write-Host "  [..] Running offline sanity tests..."
$env:EMBEDDING_BACKEND = "hash-stub"
Invoke-Native { & $venvPy -m pytest desktop\tests\ -q --no-header 2>&1 } | Select-Object -Last 15
if ($LASTEXITCODE -ne 0) {
    Write-Host "  [X] Self-test failed - see output above" -ForegroundColor Red
    Read-Host "  Press Enter to exit"
    exit 1
}
Remove-Item Env:EMBEDDING_BACKEND -ErrorAction SilentlyContinue
Write-Host "  [ok] Self-tests passed"

Write-Host ""
Write-Host "  Setup complete. Starting Fortis..." -ForegroundColor Green
Write-Host "  (First chat message downloads the AI model - about 2.7 GB, one time.)"
Write-Host ""
& $venvPy desktop\app.py
