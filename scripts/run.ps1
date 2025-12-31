<# PowerShell launcher for Windows #>
param([String[]]$Args)
python -m app.main @Args
