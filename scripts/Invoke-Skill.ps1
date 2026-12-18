<#
.SYNOPSIS
PowerShell runner for standalone skill repository mob-camera-media-compression.
#>
[CmdletBinding()]
param(
    [ValidateSet('Info', 'Checklist', 'Template', 'Validate', 'InstallLocal')]
    [string]$Mode = 'Info',
    [string]$Path = '',
    [string]$TargetDir = '.agents/skills/mob-camera-media-compression'
)

$ErrorActionPreference = 'Stop'
$SkillId = '086'
$SkillSlug = 'mob-camera-media-compression'
$RepoUrl = 'https://github.com/vbc-official/mob-camera-media-compression.git'

$RequiredInputs = @(
    @{ Field = 'Media Types & Limits'; Detail = 'Supported photo/video formats, max duration, max resolution, and target file size.' },
    @{ Field = 'Camera Features'; Detail = 'Flash, zoom, aspect ratio, QR/barcode scanning, or background upload needs.' },
    @{ Field = 'Privacy Requirements'; Detail = 'Whether EXIF GPS coordinates and camera serial metadata must be stripped.' },
    @{ Field = 'Upload Architecture'; Detail = 'Presigned URLs, chunked/resumable uploads (tus/S3 multipart), and retry rules.' }
)
$Checklist = @(
    'Lifecycle-bound camera capture flow with permission handling.',
    'EXIF-normalized, metadata-stripped image resizing pipeline.',
    'Hardware-accelerated video transcoding and thumbnail generator.',
    'Disk-streamed upload integration with temp-file cleanup.'
)

switch ($Mode) {
    'Info' {
        [PSCustomObject]@{
            Id = $SkillId
            Slug = $SkillSlug
            Title = 'Mobile Camera Capture, Image Resizing, and Video Compression Pipelines'
            Category = 'Mobile, Desktop & Extensions'
            RequiredInputs = $RequiredInputs.Count
            ChecklistItems = $Checklist.Count
            CloneCommand = "git clone $RepoUrl $TargetDir"
        } | Format-List
    }
    'Checklist' {
        for ($i = 0; $i -lt $Checklist.Count; $i++) {
            Write-Output ("{0}. [ ] {1}" -f ($i + 1), $Checklist[$i])
        }
    }
    'Template' {
        $outPath = if ($Path) { $Path } else { "$SkillSlug-input.json" }
        $tpl = [ordered]@{}
        foreach ($item in $RequiredInputs) { $tpl[$item.Field] = '' }
        $tpl | ConvertTo-Json -Depth 4 | Set-Content -Path $outPath -Encoding UTF8
        Write-Output "Created template at $outPath"
    }
    'Validate' {
        if (-not $Path -or -not (Test-Path $Path)) { throw "Provide an existing JSON file via -Path." }
        $payload = Get-Content -Path $Path -Raw -Encoding UTF8 | ConvertFrom-Json
        $missing = @()
        $present = @()
        foreach ($item in $RequiredInputs) {
            $f = $item.Field
            $val = $payload.$f
            if ($null -eq $val -or [string]::IsNullOrWhiteSpace([string]$val)) { $missing += $f } else { $present += $f }
        }
        [PSCustomObject]@{ Skill = $SkillSlug; Ready = ($missing.Count -eq 0); Present = $present; Missing = $missing } | ConvertTo-Json -Depth 4
        if ($missing.Count -gt 0) { exit 2 }
    }
    'InstallLocal' {
        git clone $RepoUrl $TargetDir
    }
}
