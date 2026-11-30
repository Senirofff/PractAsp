param([string]$BaseUrl = 'http://localhost:5057')

$ErrorActionPreference = 'Stop'

function Assert($Condition, [string]$Message) {
    if (-not $Condition) { throw $Message }
    Write-Host "PASS: $Message"
}

function Request([string]$Path, [string]$Method = 'GET', [string]$Body = '') {
    $parameters = @{
        Uri = $BaseUrl.TrimEnd('/') + $Path
        Method = $Method
        TimeoutSec = 20
        SkipHttpErrorCheck = $true
    }
    if ($Body) { $parameters.Body = $Body; $parameters.ContentType = 'application/json' }
    $response = Invoke-WebRequest @parameters
    $content = if ($response.Content -is [byte[]]) {
        [Text.Encoding]::UTF8.GetString($response.Content)
    } else { [string]$response.Content }
    [pscustomobject]@{
        Status = [int]$response.StatusCode
        Headers = $response.Headers
        Json = $(if ($content) { ConvertFrom-Json -InputObject $content -NoEnumerate } else { $null })
    }
}

# Only read catalog data. Empty auth bodies validate routing without creating accounts or logging in.
$v1 = Request '/api/products?api-version=1.0&pageSize=1'
$v2 = Request '/api/products?api-version=2.0&pageSize=1'
Assert ($v1.Status -eq 200 -and $v2.Status -eq 200) 'Both API versions return 200'
Assert ($v1.Json -is [array]) 'V1 returns an array'
Assert ($null -ne $v2.Json.pagination -and $null -ne $v2.Json.items) 'V2 returns items and pagination'
Assert ($v2.Json.pagination.pageSize -eq 1) 'V2 reports the effective page size'
if ($v1.Json.Count -gt 0) {
    $item = $v2.Json.items[0]
    Assert ($item.product.id -eq $v1.Json[0].idProduct) 'Versions describe the same product'
    Assert ($item.pricing.value -eq $v1.Json[0].price -and $item.pricing.currency -eq 'RUB') 'V2 has structured pricing'
    Assert ($item.availability.quantity -eq $v1.Json[0].stockQuantity) 'V2 has structured availability'
    Assert ($null -ne $item.medication -and $null -ne $item.product.category) 'V2 has medication and category blocks'
    foreach ($version in '1.0', '2.0') {
        $detail = Request "/api/products/$($item.product.id)?api-version=$version"
        Assert ($detail.Status -eq 200) "Shared GET by ID supports $version"
    }
}
foreach ($response in $v1, $v2) {
    $supported = $response.Headers['api-supported-versions'] -join ','
    Assert ($supported -match '1\.0' -and $supported -match '2\.0') 'Supported versions are reported in headers'
}
$missing = Request '/api/products'
$unsupported = Request '/api/products?api-version=9.0'
Assert ($missing.Status -eq 400) 'Missing api-version returns 400'
Assert ($unsupported.Status -eq 400) 'Unsupported api-version returns 400'
$normalized = Request '/api/products?api-version=2.0&page=0&pageSize=101'
Assert ($normalized.Json.pagination.page -eq 1 -and $normalized.Json.pagination.pageSize -eq 100) 'V2 pagination matches service normalization'

foreach ($name in 'all', 'v1', 'v2') {
    $document = Request "/swagger/$name/swagger.json"
    Assert ($document.Status -eq 200) "Swagger $name is generated without conflicts"
    $paths = $document.Json.paths
    $expected = switch ($name) { 'all' { @('1.0', '2.0') }; 'v1' { @('1.0') }; 'v2' { @('2.0') } }
    foreach ($route in '/api/products', '/api/products/{id}') {
        foreach ($operation in $paths.$route.PSObject.Properties) {
            $versionParameter = @($operation.Value.parameters | Where-Object { $_.name -eq 'api-version' })
            Assert ($versionParameter.Count -eq 1 -and $versionParameter[0].required) "$name $($operation.Name) $route has exactly one required version parameter"
            Assert (($versionParameter[0].schema.enum -join ',') -eq ($expected -join ',')) "$name $($operation.Name) $route has correct version choices"
        }
    }
    $schema = $paths.'/api/products'.get.responses.'200'.content.'application/json'.schema
    if ($name -eq 'v2') {
        Assert ($schema.'$ref' -like '*ProductCatalogV2Dto') 'Swagger V2 documents the V2 response contract'
    } else {
        Assert ($schema.type -eq 'array') "Swagger $name documents the V1 response contract"
    }
    foreach ($route in '/api/auth/login', '/api/auth/register') {
        Assert (@($paths.$route.post.parameters | Where-Object name -eq 'api-version').Count -eq 0) "$name $route has no version parameter"
    }
}
foreach ($route in '/api/auth/login', '/api/auth/register') {
    $response = Request $route 'POST' '{}'
    Assert ($response.Status -eq 400 -and $null -ne $response.Json.errors) "$route reaches input validation without a version"
}
Assert ((Request '/api/categories').Status -eq 200) 'Existing categories remain available without a version'
Write-Host 'API versioning checks passed.'
