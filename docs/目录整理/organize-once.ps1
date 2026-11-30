# 已执行的一次性整理记录。正式网站入口固定为外层 index.html；不要重复运行此脚本。
$ErrorActionPreference = 'Stop'
$projectRoot = [IO.Path]::GetFullPath((Join-Path $PSScriptRoot '..\..'))
$rootPrefix = $projectRoot.TrimEnd('\') + '\'
$actions = [Collections.Generic.List[object]]::new()

function Checked-Path([string] $relative) {
    $full = [IO.Path]::GetFullPath((Join-Path $projectRoot $relative))
    if (-not $full.StartsWith($rootPrefix, [StringComparison]::OrdinalIgnoreCase)) {
        throw "路径超出当前工作区: $full"
    }
    return $full
}

function Record-File([string] $from, [string] $to, [string] $action) {
    $actions.Add([ordered]@{
        action = $action
        from = [IO.Path]::GetRelativePath($projectRoot, $from).Replace('\', '/')
        to = [IO.Path]::GetRelativePath($projectRoot, $to).Replace('\', '/')
        sha256 = (Get-FileHash -LiteralPath $from -Algorithm SHA256).Hash.ToLower()
    })
}

function Move-Preserved([string] $fromRel, [string] $toRel) {
    $from = Checked-Path $fromRel
    $to = Checked-Path $toRel
    if (-not (Test-Path -LiteralPath $from)) { throw "原文件不存在: $from" }
    if (Test-Path -LiteralPath $to) { throw "目标已存在，停止以防覆盖: $to" }
    $item = Get-Item -LiteralPath $from -Force
    if ($item.PSIsContainer) {
        foreach ($file in Get-ChildItem -LiteralPath $from -File -Recurse -Force) {
            $target = Join-Path $to ([IO.Path]::GetRelativePath($from, $file.FullName))
            Record-File $file.FullName $target 'move'
        }
    } else { Record-File $from $to 'move' }
    [IO.Directory]::CreateDirectory([IO.Path]::GetDirectoryName($to)) | Out-Null
    Move-Item -LiteralPath $from -Destination $to
}

$snapshot = Checked-Path 'backups\整理前完整快照-20261129.zip'
if (-not (Test-Path -LiteralPath $snapshot)) { throw '完整备份不存在，停止整理。' }
$source = Checked-Path '椹帇鍫嗙綉绔欐渶缁堢増'
foreach ($name in @('index.html','assets','css','fonts','html')) {
    if (Test-Path -LiteralPath (Checked-Path $name)) { throw "正式目标已存在: $name" }
}

try {
    # 先复制核实后的 94 个正式文件，逐文件核对 SHA-256；保留原项目完整副本。
    foreach ($file in Get-ChildItem -LiteralPath $source -File -Recurse -Force) {
        if ($file.Name -eq '.DS_Store') { continue }
        $rel = [IO.Path]::GetRelativePath($source, $file.FullName)
        $target = Checked-Path $rel
        if (Test-Path -LiteralPath $target) { throw "文件冲突: $target" }
        [IO.Directory]::CreateDirectory([IO.Path]::GetDirectoryName($target)) | Out-Null
        Copy-Item -LiteralPath $file.FullName -Destination $target
        if ((Get-FileHash -LiteralPath $file.FullName).Hash -ne (Get-FileHash -LiteralPath $target).Hash) { throw "复制校验失败: $target" }
        Record-File $file.FullName $target 'copy-to-production'
    }
    $oldEntry = Checked-Path '打开网站.html'
    $entryBackup = Checked-Path 'backups\原打开网站.html'
    if (Test-Path -LiteralPath $entryBackup) { throw '旧入口备份已存在。' }
    Copy-Item -LiteralPath $oldEntry -Destination $entryBackup
    Record-File $oldEntry $entryBackup 'preserve-before-entry-update'

    Move-Preserved '椹帇鍫嗙綉绔欐渶缁堢増' 'backups\source-history\原运行项目'
    Move-Preserved '一帛入梦-改版完成' 'backups\source-history\嵌套交付项目'
    Move-Preserved '__MACOSX' 'backups\macos-metadata\__MACOSX'
    Move-Preserved '交付检查\关键帧' 'reference\screenshots\旧版视频关键帧'
    Move-Preserved '交付检查' 'docs\交付检查'
    Move-Preserved '交付说明.txt' 'docs\交付说明.txt'
    foreach ($archive in @('原版完整备份-20261128.zip','一帛入梦-改版完成.zip','交付检查-截图与测试.zip')) {
        Move-Preserved $archive ('backups\' + $archive)
    }
    Move-Preserved '问题1 2026-11-29 14-22-22.mp4' 'reference\videos\01-问题1.mp4'
    Move-Preserved '示范111-29 14-27-40.mp4' 'reference\videos\02-示范1.mp4'
    Move-Preserved '问题2 2026-11-29 14-25-31.mp4' 'reference\videos\03-问题2.mp4'
    Move-Preserved '示范2 2026-11-29 14-29-03.mp4' 'reference\videos\04-示范2.mp4'
    Move-Preserved '一帛入梦｜27.mp4' 'reference\videos\06-原版一帛入梦.mp4'
    Move-Preserved '汉梦 · 马王堆｜27号.mp4' 'reference\videos\07-汉梦交互参考.mp4'
} finally {
    $actions | ConvertTo-Json -Depth 5 | Set-Content -LiteralPath (Checked-Path 'docs\目录整理\文件移动和复制记录.json') -Encoding utf8
}
Write-Output ('完成文件操作记录: ' + $actions.Count)
