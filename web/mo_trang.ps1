# Opens the page on Windows with nothing to install: double-click mo-trang.cmd in the folder above.
#
# Windows cannot open the page straight from its file: a browser gives sound, the notebook and the 3D view only to an address.
# So this small server hands out the files of web/static, at 127.0.0.1 only: no other machine can reach it, and nothing is sent out.
# Written for Windows PowerShell 5.1, which every Windows 10 and 11 has. tests/test_launcher.py runs it, on GitHub on a real Windows.
param([int]$Port = 8000, [switch]$NoBrowser)
$ErrorActionPreference = 'Stop'
try { [Console]::OutputEncoding = [Text.Encoding]::UTF8 } catch { }   # without a console there is nothing to set
$slash = [IO.Path]::DirectorySeparatorChar
$root = [IO.Path]::GetFullPath([IO.Path]::Combine($PSScriptRoot, 'static')) + $slash
$url = "http://127.0.0.1:$Port/"
$types = @{
  '.html' = 'text/html; charset=utf-8'; '.css' = 'text/css; charset=utf-8'; '.js' = 'text/javascript; charset=utf-8'; '.txt' = 'text/plain; charset=utf-8'
  '.json' = 'application/json'; '.webmanifest' = 'application/manifest+json'; '.svg' = 'image/svg+xml'; '.png' = 'image/png'; '.jpg' = 'image/jpeg'
  '.webp' = 'image/webp'; '.woff2' = 'font/woff2'; '.ogg' = 'audio/ogg'; '.mp3' = 'audio/mpeg'; '.mp4' = 'video/mp4'; '.vtt' = 'text/vtt; charset=utf-8'; '.glb' = 'model/gltf-binary'; '.wasm' = 'application/wasm'
}

function Find([string]$asked) {
  # the file behind an address, or nothing: never one outside web/static
  try {
    $path = [Uri]::UnescapeDataString($asked).TrimStart('/').Replace('/', $slash)
    if ($path -eq '' -or $path.EndsWith("$slash")) { $path += 'index.html' }
    $full = [IO.Path]::GetFullPath([IO.Path]::Combine($root, $path))
    if ($full.StartsWith($root, [StringComparison]::Ordinal) -and [IO.File]::Exists($full)) { return $full }
  } catch { }   # a name that Windows does not allow
}

function Answer([Net.Sockets.TcpClient]$client) {
  $client.ReceiveTimeout = 3000
  $client.SendTimeout = 20000
  $net = $client.GetStream()
  $buffer = New-Object byte[] 16384
  $n = 0
  do {
    $got = $net.Read($buffer, $n, $buffer.Length - $n)
    $n += $got
    $head = [Text.Encoding]::ASCII.GetString($buffer, 0, $n)
  } while ($got -gt 0 -and $n -lt $buffer.Length -and -not $head.Contains("`r`n`r`n"))
  if ($head -notmatch '^(GET|HEAD) (/[^ ?#]*)') { return }
  $method = $Matches[1]
  $file = Find $Matches[2]
  if ($file) {
    $status = '200 OK'
    $type = $types[[IO.Path]::GetExtension($file).ToLowerInvariant()]
    if (-not $type) { $type = 'application/octet-stream' }
    $body = [IO.File]::ReadAllBytes($file)
  } else {
    $status = '404 Not Found'
    $type = $types['.txt']
    $body = [Text.Encoding]::UTF8.GetBytes('Không có trang này.')
  }
  $lines = "HTTP/1.1 $status", "Content-Type: $type", "Content-Length: $($body.Length)", 'Cache-Control: no-cache', 'X-Content-Type-Options: nosniff', 'Connection: close', '', ''
  $top = [Text.Encoding]::ASCII.GetBytes($lines -join "`r`n")
  $net.Write($top, 0, $top.Length)
  if ($method -eq 'GET') { $net.Write($body, 0, $body.Length) }
  $net.Flush()
}

$listener = New-Object Net.Sockets.TcpListener ([Net.IPAddress]::Loopback), $Port
try { $listener.Start() } catch {
  # the door is taken: by this very page, opened before, or by another program. Always the same door, or the notebook of the yard would seem lost
  try {
    $question = [Net.WebRequest]::Create($url)
    $question.Timeout = 3000
    $question.Proxy = $null
    $mine = (New-Object IO.StreamReader $question.GetResponse().GetResponseStream()).ReadToEnd() -match '<title>Nghe T'
  } catch { $mine = $false }
  if (-not $mine) {
    Write-Host "Cổng $Port đang có chương trình khác dùng. Tắt chương trình đó rồi bấm đúp lại."
    exit 1
  }
  Write-Host 'Trang đã mở sẵn từ trước.'
  if (-not $NoBrowser) { Start-Process $url }
  exit 0
}
Write-Host ''
Write-Host "  Trang Nghe Tổ đang mở ở $url"
Write-Host '  Để cửa sổ này mở trong lúc xem. Xem xong thì đóng nó lại.'
Write-Host '  Chỉ máy này vào được trang, không có gì gửi ra ngoài.'
if (-not $NoBrowser) { Start-Process $url }

# a browser opens lines ahead of time and says nothing on them: only a line with a question on it is answered, the others wait their turn
$waiting = New-Object Collections.ArrayList
while ($true) {
  while ($listener.Pending()) { [void]$waiting.Add(@{ client = $listener.AcceptTcpClient(); since = [DateTime]::UtcNow }) }
  $busy = $false
  foreach ($one in @($waiting)) {
    $asks = $one.client.Available -gt 0
    if (-not $asks -and ([DateTime]::UtcNow - $one.since).TotalSeconds -lt 60) { continue }
    [void]$waiting.Remove($one)
    $busy = $true
    try { if ($asks) { Answer $one.client } } catch { } finally { $one.client.Close() }   # the page was closed meanwhile
  }
  if (-not $busy) { Start-Sleep -Milliseconds 10 }
}
