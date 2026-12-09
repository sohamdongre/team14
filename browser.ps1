param([switch]$NoBrowser, [switch]$Terminal)
$ErrorActionPreference = 'Stop'
Set-Location -LiteralPath $PSScriptRoot
$OutputEncoding = [Text.UTF8Encoding]::new($false)
[Console]::OutputEncoding = $OutputEncoding
$env:PYTHONIOENCODING = 'utf-8'
$env:PYTHONDONTWRITEBYTECODE = '1'

# Prefer the Windows launcher, then a normal Python install, then PATH.
$candidates = @()
$launcher = Get-Command py.exe -ErrorAction SilentlyContinue
if ($launcher) { $candidates += $launcher.Source }
$candidates += @(Get-ChildItem "$env:LOCALAPPDATA\Programs\Python\Python*\python.exe" -ErrorAction SilentlyContinue | Sort-Object FullName -Descending | ForEach-Object FullName)
$candidates += @(Get-ChildItem "$env:USERPROFILE\AppData\Local\Programs\Python\Python*\python.exe" -ErrorAction SilentlyContinue | Sort-Object FullName -Descending | ForEach-Object FullName)
$onPath = Get-Command python.exe -ErrorAction SilentlyContinue
if ($onPath -and $onPath.Source -notlike '*\WindowsApps\python.exe') { $candidates += $onPath.Source }
$python = $null
foreach ($candidate in $candidates) {
    $pythonArgs = @()
    if ([IO.Path]::GetFileName($candidate) -eq 'py.exe') { $pythonArgs = @('-3') }
    try {
        $probe = & $candidate @pythonArgs -c "import sys; print(sys.version_info.major)" 2>$null
        if ($LASTEXITCODE -eq 0 -and $probe -eq '3') { $python = $candidate; break }
    } catch { continue }
}
if (!$python) { throw 'Python 3 could not be found. Install Python 3 for Windows, then reopen START_BROWSER.cmd.' }

if ($Terminal) { & $python @pythonArgs app.py; exit $LASTEXITCODE }
$listener = [Net.Sockets.TcpListener]::new([Net.IPAddress]::Loopback,48726)
try { $listener.Start() } catch {
    $listener = [Net.Sockets.TcpListener]::new([Net.IPAddress]::Loopback,0)
    $listener.Start()
}
$origin = 'http://127.0.0.1:' + $listener.LocalEndpoint.Port
Write-Host "SeatWise is running at $origin/ . Leave this window open."
if (!$NoBrowser) { try { Start-Process "$origin/" } catch { Write-Host "Open $origin/ in your browser." } }

$files = @{'/'=@('index.html','text/html')}
while ($true) {
    $client = $listener.AcceptTcpClient()
    try {
        $stream = $client.GetStream()
        $stream.ReadTimeout = 3000
        $reader = [IO.StreamReader]::new($stream,[Text.Encoding]::ASCII)
        $first = $reader.ReadLine()
        if (!$first) { continue }
        $verb,$path,$version = $first.Split(' ')
        $headers = @{}
        while ($line = $reader.ReadLine()) {
            $parts = $line.Split(':',2)
            if ($parts.Length -eq 2) { $headers[$parts[0]] = $parts[1].Trim() }
        }
        $status = '200 OK'
        $kind = 'text/plain'
        if ($headers['Host'] -ne $origin.Substring(7) -or ($headers['Origin'] -and $headers['Origin'] -ne $origin)) {
            $status = '403 Forbidden'; $body = 'Use the local address printed by SeatWise.'
        } elseif ($verb -eq 'GET' -and $files.ContainsKey($path)) {
            $asset = $files[$path]
            $body = [IO.File]::ReadAllText((Join-Path $PSScriptRoot $asset[0]))
            $kind = $asset[1]
        } elseif ($verb -eq 'GET' -and $path -eq '/roster') {
            $body = ('ROSTER' | & $python @pythonArgs app.py | Out-String)
            if ($LASTEXITCODE -ne 0) { throw 'Python could not load the roster.' }
        } elseif ($verb -eq 'POST' -and $path -eq '/run' -and $headers['Content-Type'] -eq 'application/x-seatwise') {
            $length = [int]$headers['Content-Length']
            if ($length -lt 1 -or $length -gt 100000) { throw 'Invalid request length.' }
            $buffer = New-Object char[] $length
            if ($reader.ReadBlock($buffer,0,$length) -ne $length) { throw 'Incomplete request.' }
            $request = [Uri]::UnescapeDataString((-join $buffer))
            $body = ($request | & $python @pythonArgs app.py | Out-String)
            if ($LASTEXITCODE -ne 0) { throw 'Python could not read the request.' }
        } else { $status = '404 Not Found'; $body = 'Not found.' }
    } catch {
        $status = '400 Bad Request'; $kind = 'text/plain'; $body = $_.Exception.Message
    } finally {
        try {
            if ($first) {
                $bytes = [Text.Encoding]::UTF8.GetBytes($body)
                $head = [Text.Encoding]::ASCII.GetBytes("HTTP/1.1 $status`r`nContent-Type: $kind; charset=utf-8`r`nContent-Length: "+$bytes.Length+"`r`nCache-Control: no-store`r`nConnection: close`r`n`r`n")
                $stream.Write($head,0,$head.Length)
                $stream.Write($bytes,0,$bytes.Length)
            }
        } catch { } finally { $client.Close(); $first = $null }
    }
}
