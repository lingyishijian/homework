# 打包提交用：只复制项目需要的文件，排除虚拟环境、密钥和缓存。
# 用法：powershell -ExecutionPolicy Bypass -File tools\package_submission.ps1
# 产物：E:\flasks\_submit\生物医学数据库实验-提交包.zip

$ErrorActionPreference = "Stop"

$root = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)
$outDir = Join-Path $root "_submit"
$zipPath = Join-Path $outDir "生物医学数据库实验-提交包.zip"
$stage = Join-Path $outDir "stage"

if (Test-Path $outDir) { Remove-Item $outDir -Recurse -Force }
New-Item -ItemType Directory $outDir | Out-Null
New-Item -ItemType Directory $stage | Out-Null

# 需要提交的内容
$include = @(
    "src",
    "migrations",
    "tests",
    "tools",
    "docs",
    "db",
    "run.py",
    "start.bat",
    "README.md",
    ".env.example",
    ".gitignore",
    ".python-version",
    "pyproject.toml",
    "uv.lock"
)

# 明确排除的东西（即使出现在上面目录里）
$excludeNames = @(".env", "__pycache__", ".venv", "*.pyc", ".pytest_cache", "_submit", "*.log")

foreach ($item in $include) {
    $src = Join-Path $root $item
    if (Test-Path $src) {
        Copy-Item $src -Destination $stage -Recurse -Force
    }
}

# 递归清理排除项
Get-ChildItem $stage -Recurse -Force -Include $excludeNames |
    Where-Object { $_.FullName -notlike "*\.env.example" } |
    Remove-Item -Recurse -Force -ErrorAction SilentlyContinue

if (Test-Path $zipPath) { Remove-Item $zipPath -Force }
Compress-Archive -Path (Join-Path $stage "*") -DestinationPath $zipPath -CompressionLevel Optimal

Remove-Item $stage -Recurse -Force

$sizeMB = [math]::Round((Get-Item $zipPath).Length / 1MB, 2)
Write-Host "已生成提交包：$zipPath（$sizeMB MB）" -ForegroundColor Green
Write-Host "已排除：.venv、.env（含本机数据库密码）、__pycache__、.git" -ForegroundColor Yellow
Write-Host "包含：源代码、迁移脚本、文档与截图、SQLite 演示库 db/demo.sqlite3、PostgreSQL 备份 db/class_flsak.sql"
