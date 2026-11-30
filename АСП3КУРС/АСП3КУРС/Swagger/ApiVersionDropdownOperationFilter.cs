using System.Text.Json.Nodes;
using Asp.Versioning;
using Microsoft.AspNetCore.Mvc.Abstractions;
using Microsoft.OpenApi;
using Swashbuckle.AspNetCore.SwaggerGen;

namespace АСП3курс.Swagger;

public sealed class ApiVersionDropdownOperationFilter : IOperationFilter
{
    public void Apply(OpenApiOperation operation, OperationFilterContext context)
    {
        var metadata = context.ApiDescription.ActionDescriptor.GetApiVersionMetadata();
        if (metadata.IsApiVersionNeutral)
            return;

        var model = metadata.Map(ApiVersionMapping.Explicit | ApiVersionMapping.Implicit);
        // A combined document can switch between every version supported by this action.
        // GetAll/GetAllV2 are represented by GetAll; their combined choice comes from the controller.
        var versions = context.Document.Info.Version == "all"
            ? metadata.Map(ApiVersionMapping.Implicit).ImplementedApiVersions
            : model.ImplementedApiVersions;
        var values = versions.Select(version => version.ToString())
            .Where(version => context.Document.Info.Version == "all" || version == context.Document.Info.Version)
            .Distinct().Order().ToArray();
        if (values.Length == 0)
            return;

        operation.Parameters ??= [];
        // ApiExplorer may already have supplied this parameter. Replace it instead of duplicating it.
        foreach (var parameter in operation.Parameters.Where(p =>
                     p.Name == "api-version" && p.In == ParameterLocation.Query).ToArray())
            operation.Parameters.Remove(parameter);

        operation.Parameters.Add(new OpenApiParameter
        {
            Name = "api-version",
            In = ParameterLocation.Query,
            Required = true,
            Description = "Обязательная версия API. Запрос без версии возвращает 400.",
            Schema = new OpenApiSchema
            {
                Type = JsonSchemaType.String,
                Enum = values.Select(value => (JsonNode)JsonValue.Create(value)!).ToList(),
                Default = JsonValue.Create(values[0])
            }
        });
    }
}
