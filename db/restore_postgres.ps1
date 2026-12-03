# 用本目录下的 class_flsak.sql 还原 PostgreSQL 实验库（结构 + 演示数据）。
#
# 用法：
#   powershell -ExecutionPolicy Bypass -File db\restore_postgres.ps1
#   powershell -ExecutionPolicy Bypass -File db\restore_postgres.ps1 -Recreate
#
# 需要本机已安装 PostgreSQL 并知道 postgres 用户密码；
# 密码可通过环境变量 PGPASSWORD 传入，否则脚本会提示输入。

param(
    [string]$PgBin = "C:\Program Files\PostgreSQL\19\bin",
    [string]$DbHost = "127.0.0.1",
    [int]$Port = 5432,
    [string]$User = "postgres",
    [string]$Database = "class_flsak",
    [string]$DumpFile = "",
    [switch]$Recreate
)

$ErrorActionPreference = "Stop"
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
if (-not $DumpFile) { $DumpFile = Join-Path $here "class_flsak.sql" }

$psql = Join-Path $PgBin "psql.exe"
if (-not (Test-Path $psql)) { throw "找不到 psql.exe：$psql（可用 -PgBin 指定 PostgreSQL 的 bin 目录）" }
if (-not (Test-Path $DumpFile)) { throw "找不到备份文件：$DumpFile" }

if (-not $env:PGPASSWORD) {
    $secure = Read-Host "请输入 $User 用户的密码" -AsSecureString
    $env:PGPASSWORD = [Runtime.InteropServices.Marshal]::PtrToStringAuto(
        [Runtime.InteropServices.Marshal]::SecureStringToBSTR($secure)
    )
}

Write-Host "目标：$DbHost`:$Port / $Database" -ForegroundColor Cyan

$exists = & $psql -h $DbHost -p $Port -U $User -d postgres -tAc "select 1 from pg_database where datname='$Database'"
if ($exists -ne "1") {
    Write-Host "数据库 $Database 不存在，正在创建..." -ForegroundColor Yellow
    & $psql -h $DbHost -p $Port -U $User -d postgres -c "CREATE DATABASE $Database"
}
elseif ($Recreate) {
    Write-Host "数据库 $Database 已存在，按 -Recreate 重建..." -ForegroundColor Yellow
    & $psql -h $DbHost -p $Port -U $User -d postgres -c "DROP DATABASE $Database WITH (FORCE)"
    & $psql -h $DbHost -p $Port -U $User -d postgres -c "CREATE DATABASE $Database"
}
else {
    Write-Host "数据库 $Database 已存在（如需清空重建请加 -Recreate）" -ForegroundColor Yellow
}

Write-Host "正在导入 $DumpFile ..." -ForegroundColor Cyan
& $psql -h $DbHost -p $Port -U $User -d $Database -v ON_ERROR_STOP=1 -f $DumpFile
if ($LASTEXITCODE -ne 0) { throw "导入失败，请检查备份文件与目标库状态" }

Write-Host "完成。核对数据：" -ForegroundColor Green
& $psql -h $DbHost -p $Port -U $User -d $Database -tAc "select 'donor='||count(*) from donor union all select 'sample='||count(*) from sample union all select 'app_user='||count(*) from app_user"
