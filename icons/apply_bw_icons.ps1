$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Drawing

$iconDir = "d:\widget\icons"
New-Item -ItemType Directory -Path $iconDir -Force | Out-Null

function New-MultiSizeIco {
    param(
        [string]$OutPath,
        [scriptblock]$DrawAction
    )
    $sizes = @(16, 32, 48, 64, 256)
    $pngList = @()

    foreach ($sz in $sizes) {
        $bmp = New-Object System.Drawing.Bitmap($sz, $sz, [System.Drawing.Imaging.PixelFormat]::Format32bppArgb)
        $g = [System.Drawing.Graphics]::FromImage($bmp)
        $g.SmoothingMode = [System.Drawing.Drawing2D.SmoothingMode]::AntiAlias
        $g.PixelOffsetMode = [System.Drawing.Drawing2D.PixelOffsetMode]::HighQuality
        $g.Clear([System.Drawing.Color]::Transparent)

        # Normalize drawing to a 256x256 coordinate space
        $scale = $sz / 256.0
        $g.ScaleTransform($scale, $scale)
        & $DrawAction $g

        $ms = New-Object System.IO.MemoryStream
        $bmp.Save($ms, [System.Drawing.Imaging.ImageFormat]::Png)
        $pngList += ,($sz, $ms.ToArray())

        $ms.Dispose()
        $g.Dispose()
        $bmp.Dispose()
    }

    # Pack PNG frames into standard Windows ICO container
    $fs = [System.IO.File]::Create($OutPath)
    $bw = New-Object System.IO.BinaryWriter($fs)
    # ICONDIR header: reserved=0, type=1 (icon), count
    $bw.Write([uint16]0)
    $bw.Write([uint16]1)
    $bw.Write([uint16]$pngList.Count)

    $offset = 6 + (16 * $pngList.Count)
    foreach ($entry in $pngList) {
        $sz = $entry[0]
        $bytes = $entry[1]
        $dim = if ($sz -ge 256) { [byte]0 } else { [byte]$sz }
        $bw.Write($dim)                 # width
        $bw.Write($dim)                 # height
        $bw.Write([byte]0)              # color count
        $bw.Write([byte]0)              # reserved
        $bw.Write([uint16]1)            # planes
        $bw.Write([uint16]32)           # bpp
        $bw.Write([uint32]$bytes.Length)
        $bw.Write([uint32]$offset)
        $offset += $bytes.Length
    }
    foreach ($entry in $pngList) {
        $bw.Write([byte[]]$entry[1])
    }
    $bw.Close()
    $fs.Close()
}

function Add-RoundedRectPath {
    param($path, [float]$x, [float]$y, [float]$w, [float]$h, [float]$r)
    $d = $r * 2
    $path.AddArc($x, $y, $d, $d, 180, 90)
    $path.AddArc($x + $w - $d, $y, $d, $d, 270, 90)
    $path.AddArc($x + $w - $d, $y + $h - $d, $d, $d, 0, 90)
    $path.AddArc($x, $y + $h - $d, $d, $d, 90, 90)
    $path.CloseFigure()
}

# Colors
$cFill   = [System.Drawing.Color]::FromArgb(255, 16, 16, 16)
$cDark   = [System.Drawing.Color]::FromArgb(255, 34, 34, 34)
$cGrey   = [System.Drawing.Color]::FromArgb(255, 130, 130, 130)
$cWhite  = [System.Drawing.Color]::FromArgb(255, 240, 240, 240)

$bFill  = New-Object System.Drawing.SolidBrush($cFill)
$bDark  = New-Object System.Drawing.SolidBrush($cDark)
$bGrey  = New-Object System.Drawing.SolidBrush($cGrey)
$bWhite = New-Object System.Drawing.SolidBrush($cWhite)

$pWhite = New-Object System.Drawing.Pen($cWhite, 12)
$pWhite.LineJoin = [System.Drawing.Drawing2D.LineJoin]::Round
$pWhite.StartCap = [System.Drawing.Drawing2D.LineCap]::Round
$pWhite.EndCap   = [System.Drawing.Drawing2D.LineCap]::Round

$pThin = New-Object System.Drawing.Pen($cWhite, 10)
$pThin.StartCap = [System.Drawing.Drawing2D.LineCap]::Round
$pThin.EndCap   = [System.Drawing.Drawing2D.LineCap]::Round

$pMuted = New-Object System.Drawing.Pen($cGrey, 9)
$pMuted.StartCap = [System.Drawing.Drawing2D.LineCap]::Round
$pMuted.EndCap   = [System.Drawing.Drawing2D.LineCap]::Round

# 1. This PC (minimalist monochrome monitor)
$pcPath = Join-Path $iconDir "this_pc.ico"
New-MultiSizeIco -OutPath $pcPath -DrawAction {
    param($g)
    # Monitor outer screen
    $gp = New-Object System.Drawing.Drawing2D.GraphicsPath
    Add-RoundedRectPath $gp 24 34 208 140 16
    $g.FillPath($bFill, $gp)
    $g.DrawPath($pWhite, $gp)
    $gp.Dispose()

    # Subtle inner screen accent line
    $g.DrawLine($pMuted, 48, 60, 108, 60)

    # Stand neck + base
    $g.FillRectangle($bWhite, 118, 174, 20, 32)
    $g.DrawLine($pWhite, 76, 212, 180, 212)
}

# 2. Recycle Bin Empty (minimalist monochrome bin)
$emptyPath = Join-Path $iconDir "recycle_empty.ico"
New-MultiSizeIco -OutPath $emptyPath -DrawAction {
    param($g)
    # Bin body (trapezoid)
    $pts = [System.Drawing.PointF[]]@(
        (New-Object System.Drawing.PointF(54, 72)),
        (New-Object System.Drawing.PointF(202, 72)),
        (New-Object System.Drawing.PointF(184, 224)),
        (New-Object System.Drawing.PointF(72, 224))
    )
    $g.FillPolygon($bFill, $pts)
    $g.DrawPolygon($pWhite, $pts)

    # Lid + handle
    $g.DrawLine($pWhite, 40, 56, 216, 56)
    $g.DrawLine($pWhite, 100, 34, 156, 34)
    $g.DrawLine($pWhite, 100, 34, 100, 56)
    $g.DrawLine($pWhite, 156, 34, 156, 56)

    # Vertical ribs
    $g.DrawLine($pMuted, 102, 104, 106, 194)
    $g.DrawLine($pMuted, 128, 104, 128, 194)
    $g.DrawLine($pMuted, 154, 104, 150, 194)
}

# 3. Recycle Bin Full (same bin + crumpled white paper shapes inside)
$fullPath = Join-Path $iconDir "recycle_full.ico"
New-MultiSizeIco -OutPath $fullPath -DrawAction {
    param($g)
    # Paper peeking from top
    $paper1 = [System.Drawing.PointF[]]@(
        (New-Object System.Drawing.PointF(68, 72)),
        (New-Object System.Drawing.PointF(86, 32)),
        (New-Object System.Drawing.PointF(126, 46)),
        (New-Object System.Drawing.PointF(158, 28)),
        (New-Object System.Drawing.PointF(188, 72))
    )
    $g.FillPolygon($bGrey, $paper1)
    $g.DrawPolygon($pThin, $paper1)

    # Bin body
    $pts = [System.Drawing.PointF[]]@(
        (New-Object System.Drawing.PointF(54, 74)),
        (New-Object System.Drawing.PointF(202, 74)),
        (New-Object System.Drawing.PointF(184, 224)),
        (New-Object System.Drawing.PointF(72, 224))
    )
    $g.FillPolygon($bFill, $pts)
    $g.DrawPolygon($pWhite, $pts)

    # Top rim
    $g.DrawLine($pWhite, 42, 74, 214, 74)

    # Vertical ribs
    $g.DrawLine($pMuted, 102, 106, 106, 194)
    $g.DrawLine($pMuted, 128, 106, 128, 194)
    $g.DrawLine($pMuted, 154, 106, 150, 194)
}

# Apply to Windows Registry for current user
$pcReg = "HKCU:\Software\Microsoft\Windows\CurrentVersion\Explorer\CLSID\{20D04FE0-3AEA-1069-A2D8-08002B30309D}\DefaultIcon"
$rbReg = "HKCU:\Software\Microsoft\Windows\CurrentVersion\Explorer\CLSID\{645FF040-5081-101B-9F08-00AA002F954E}\DefaultIcon"

New-Item -Path $pcReg -Force | Out-Null
Set-ItemProperty -Path $pcReg -Name "(default)" -Value "$pcPath,0"

New-Item -Path $rbReg -Force | Out-Null
Set-ItemProperty -Path $rbReg -Name "(default)" -Value "$emptyPath,0"
Set-ItemProperty -Path $rbReg -Name "empty" -Value "$emptyPath,0"
Set-ItemProperty -Path $rbReg -Name "full" -Value "$fullPath,0"

# Notify Explorer to refresh desktop icons immediately
Add-Type -TypeDefinition @"
using System;
using System.Runtime.InteropServices;
public class ShellRefresh {
    [DllImport("shell32.dll")]
    public static extern void SHChangeNotify(int wEventId, int uFlags, IntPtr dwItem1, IntPtr dwItem2);
}
"@
[ShellRefresh]::SHChangeNotify(0x08000000, 0x0000, [IntPtr]::Zero, [IntPtr]::Zero)

Write-Output "Generated and applied icons:"
Get-ChildItem $iconDir *.ico | Select-Object Name, Length
