# Tab completion for `packwright` in PowerShell. Load it from your profile:
#   . C:\path\to\Packwright\completion.ps1
Register-ArgumentCompleter -Native -CommandName packwright -ScriptBlock {
    param($word, $ast, $cursor)
    # The words already typed, without the one being completed.
    $typed = @($ast.CommandElements | ForEach-Object { $_.ToString() })
    if ($word) { $typed = @($typed[0..($typed.Count - 2)]) }
    # Flavours and projects are read from the devpack of the folder you are in.
    $folder = '.', 'devpack' | Where-Object { Test-Path "$_\devpack.json" } | Select-Object -First 1
    $options = if ($typed.Count -eq 1) {
        'play', 'build', 'check', 'lock', 'fetch', 'package', 'resolve', 'inventory', 'update', 'init', 'landmarks'
    } elseif ($typed[1] -eq 'play' -and $folder) {
        # What follows `play`: one flavour at most, and each option and project once.
        $after = @($typed | Select-Object -Skip 2)
        $flavours = @(Get-ChildItem "$folder\flavours\*.json" | ForEach-Object BaseName)
        $chosen = @($after | Where-Object { $flavours -contains $_ }).Count -gt 0 -and $after[0] -ne '--with'
        $left = @('--with', '--refresh' | Where-Object { $after -notcontains $_ })
        if ($after.Count -gt 0 -and ($after[-1] -eq '--with' -or ($after -contains '--with' -and $after[-1] -notlike '--*'))) {
            $projects = (Get-Content "$folder\devpack.json" -Raw | ConvertFrom-Json).projects.PSObject.Properties.Name
            @($projects | Where-Object { $after -notcontains $_ }) + $left
        } elseif ($chosen) {
            $left
        } else {
            $flavours + $left
        }
    } elseif ($typed[1] -eq 'landmarks' -and $typed.Count -eq 2) {
        'new', 'build', 'check', 'rename', 'ship'
    }
    $options | Where-Object { $_ -like "$word*" }
}
