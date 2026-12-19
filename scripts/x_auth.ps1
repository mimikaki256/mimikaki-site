# Xの自動投稿に使う「最初の refresh token」を、自分のパソコンで作るスクリプト（Windows PowerShell）。
# 使い方：PowerShell を開いて、このファイルの中身をすべて貼り付けて Enter。
# ・Client ID と Client Secret を聞かれるので、Xの開発者コンソールからコピーして貼る（画面には表示されない）。
# ・ブラウザでXの許可画面が開くので「アプリにアクセスを許可」を押す。
# ・できた refresh token はクリップボードにコピーされる（画面には表示しない）。
#   GitHub の Secrets「X_REFRESH_TOKEN」に貼り付けて保存する。チャットには貼らないこと。
& {
  $ErrorActionPreference = 'Stop'
  [Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
  $port = 8765
  $redirect = "http://127.0.0.1:$port/callback"
  $clientId = (Read-Host 'Client ID を貼り付けて Enter').Trim()
  $sec = Read-Host 'Client Secret を貼り付けて Enter（表示されません）' -AsSecureString
  $clientSecret = [Runtime.InteropServices.Marshal]::PtrToStringBSTR([Runtime.InteropServices.Marshal]::SecureStringToBSTR($sec)).Trim()

  function B64Url([byte[]]$b) { [Convert]::ToBase64String($b).TrimEnd('=').Replace('+','-').Replace('/','_') }
  $rng = [Security.Cryptography.RandomNumberGenerator]::Create()
  $buf = New-Object byte[] 32; $rng.GetBytes($buf); $verifier = B64Url $buf
  $buf2 = New-Object byte[] 16; $rng.GetBytes($buf2); $state = B64Url $buf2
  $sha = [Security.Cryptography.SHA256]::Create()
  $challenge = B64Url ($sha.ComputeHash([Text.Encoding]::ASCII.GetBytes($verifier)))

  $scope = [Uri]::EscapeDataString('tweet.read tweet.write users.read offline.access')
  $url = "https://x.com/i/oauth2/authorize?response_type=code&client_id=$([Uri]::EscapeDataString($clientId))" +
         "&redirect_uri=$([Uri]::EscapeDataString($redirect))&scope=$scope&state=$state" +
         "&code_challenge=$challenge&code_challenge_method=S256"

  # 管理者権限なしで動くように、HTTP.sys ではなく TCP で待ち受ける
  $listener = New-Object Net.Sockets.TcpListener([Net.IPAddress]::Loopback, $port)
  $listener.Start()
  Write-Host 'ブラウザでXの許可画面を開きます。「アプリにアクセスを許可」を押してください...'
  Start-Process $url
  $q = @{}
  try {
    while ($true) {
      $client = $listener.AcceptTcpClient()
      $stream = $client.GetStream()
      $reader = New-Object IO.StreamReader($stream)
      $line = $reader.ReadLine()          # 例: GET /callback?state=...&code=... HTTP/1.1
      $path = ($line -split ' ')[1]
      $ok = $path -like '/callback*'
      if ($ok) {
        $query = ($path -split '\?', 2)[1]
        foreach ($kv in ($query -split '&')) {
          $pair = $kv -split '=', 2
          if ($pair.Count -eq 2) { $q[[Uri]::UnescapeDataString($pair[0])] = [Uri]::UnescapeDataString($pair[1]) }
        }
      }
      $html = if ($ok) { '<meta charset="utf-8"><p style="font-size:20px">完了しました。PowerShell の画面に戻ってください。</p>' } else { 'not found' }
      $bytes = [Text.Encoding]::UTF8.GetBytes($html)
      $head = [Text.Encoding]::ASCII.GetBytes("HTTP/1.1 $(if ($ok) {'200 OK'} else {'404 Not Found'})`r`nContent-Type: text/html; charset=utf-8`r`nContent-Length: $($bytes.Length)`r`nConnection: close`r`n`r`n")
      $stream.Write($head, 0, $head.Length); $stream.Write($bytes, 0, $bytes.Length); $stream.Flush(); $client.Close()
      if ($ok) { break }
    }
  } finally { $listener.Stop() }
  if ($q['error']) { throw "許可されませんでした: $($q['error'])" }
  if ($q['state'] -ne $state) { throw 'state が一致しません（やり直してください）' }

  $basic = [Convert]::ToBase64String([Text.Encoding]::ASCII.GetBytes("$($clientId):$($clientSecret)"))
  $body = @{ code = $q['code']; grant_type = 'authorization_code'; redirect_uri = $redirect; code_verifier = $verifier }
  $tok = Invoke-RestMethod -Method Post -Uri 'https://api.x.com/2/oauth2/token' `
         -Headers @{ Authorization = "Basic $basic" } -ContentType 'application/x-www-form-urlencoded' -Body $body
  if (-not $tok.refresh_token) { throw 'refresh token が返ってきませんでした（offline.access の許可を確認）' }
  Set-Clipboard -Value $tok.refresh_token
  Write-Host ''
  Write-Host '成功しました。refresh token をクリップボードにコピーしました。' -ForegroundColor Green
  Write-Host 'GitHub の Secrets「X_REFRESH_TOKEN」に貼り付けて保存してください（チャットには貼らないでください）。'
}
