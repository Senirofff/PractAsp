using Asp.Versioning.ApiExplorer;
using Asp.Versioning;
using Microsoft.AspNetCore.Mvc.Abstractions;
using Microsoft.AspNetCore.Mvc.ApiExplorer;
using Microsoft.Extensions.Options;
using Microsoft.OpenApi;
using Swashbuckle.AspNetCore.SwaggerGen;

namespace АСП3курс.Swagger;

public sealed class ConfigureSwaggerOptions(IApiVersionDescriptionProvider provider)
    : IConfigureOptions<SwaggerGenOptions>
{
    public void Configure(SwaggerGenOptions options)
    {
        options.SwaggerDoc("all", new OpenApiInfo
        {
            Title = "API интернет-аптеки",
            Version = "all",
            Description = "Выберите api-version в параметрах операции. В общем документе GET /api/products " +
                "показывает схему 1.0. Для точной схемы ответа 2.0 выберите документ API 2.0. " +
                "GET по ID и операции записи имеют одинаковый контракт в обеих версиях."
        });
        foreach (var version in provider.ApiVersionDescriptions)
            options.SwaggerDoc(version.GroupName, new OpenApiInfo
            {
                Title = "API интернет-аптеки",
                Version = version.ApiVersion.ToString()
            });

        options.DocInclusionPredicate((document, api) =>
        {
            if (document != "all")
                return api.GroupName == document;

            var metadata = api.ActionDescriptor.GetApiVersionMetadata();
            // ApiExplorer describes neutral and shared actions once per version.
            // Include one description of the SAME action, preserving distinct conflicting actions.
            if (metadata.IsApiVersionNeutral)
                return api.GroupName == provider.ApiVersionDescriptions[0].GroupName;

            var versions = metadata.Map(ApiVersionMapping.Explicit | ApiVersionMapping.Implicit)
                .ImplementedApiVersions;
            return api.GetApiVersion() == versions.Min();
        });
        options.ResolveConflictingActions(VersionedActionConflictResolver.Resolve);
        options.OperationFilter<ApiVersionDropdownOperationFilter>();
    }
}
