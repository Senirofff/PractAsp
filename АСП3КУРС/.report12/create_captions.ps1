$ErrorActionPreference = 'Stop'
$taskDirectory = $PSScriptRoot
$content = Get-Content -LiteralPath (Join-Path $taskDirectory 'report_content.json') -Raw -Encoding utf8 | ConvertFrom-Json
$word = New-Object -ComObject Word.Application
try {
    $word.Visible = $false
    $word.DisplayAlerts = 0
    try { $label = $word.CaptionLabels.Item('Рисунок') } catch { $label = $word.CaptionLabels.Add('Рисунок') }
    $document = $word.Documents.Add()
    foreach ($block in $content.blocks) {
        $range = $document.Range($document.Content.End - 1, $document.Content.End - 1)
        $range.InsertCaption('Рисунок', (' - ' + $block.caption), '', 1, 0)
        $document.Content.InsertAfter("`r")
    }
    $document.Fields.Update() | Out-Null
    $document.SaveAs2((Join-Path $taskDirectory 'native-captions.docx'), 16)
    "Native Word caption fields: $($document.Fields.Count)"
    $document.Close(0)
} finally { $word.Quit() }
