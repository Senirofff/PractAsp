param([string]$OutputPdf = 'final-review.pdf')
$ErrorActionPreference = 'Stop'
$source = Join-Path (Split-Path $PSScriptRoot) 'Практическая работа №12 Баранов Денис Алексеевич.docx'
$word = New-Object -ComObject Word.Application
try {
    $word.Visible = $false
    $word.DisplayAlerts = 0
    $document = $word.Documents.Open($source, $false, $true)
    $document.Fields.Update() | Out-Null
    $document.Repaginate()
    $document.Fields.Update() | Out-Null
    $pageCount = $document.ComputeStatistics(2)
    $document.ExportAsFixedFormat((Join-Path $PSScriptRoot $OutputPdf), 17)
    $pageCount | Set-Content -LiteralPath (Join-Path $PSScriptRoot 'page-count.txt')
    $details = foreach ($field in $document.Fields) {
        [pscustomobject]@{Code=$field.Code.Text; Result=$field.Result.Text}
    }
    $details | ConvertTo-Json | Set-Content -LiteralPath (Join-Path $PSScriptRoot 'word-fields.json') -Encoding utf8
    "Pages: $pageCount; fields: $($document.Fields.Count); figures: $($document.InlineShapes.Count)"
    $document.Close(0)
} finally { $word.Quit() }
