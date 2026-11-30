using Asp.Versioning;
using Microsoft.AspNetCore.Mvc.ApiExplorer;
using Microsoft.AspNetCore.Mvc.Controllers;
using АСП3курс.Controllers;

namespace АСП3курс.Swagger;

public static class VersionedActionConflictResolver
{
    public static ApiDescription Resolve(IEnumerable<ApiDescription> descriptions)
    {
        var candidates = descriptions.ToArray();
        // Only this exact, intentional pair may share an OpenAPI method/path.
        // Unknown duplicates must remain visible as configuration errors.
        if (candidates.Length == 2 && candidates.All(api =>
                api.HttpMethod == "GET" && api.RelativePath == "api/products" &&
                api.ActionDescriptor is ControllerActionDescriptor action &&
                action.ControllerTypeInfo.AsType() == typeof(ProductsController)) &&
            IsAction(candidates, nameof(ProductsController.GetAll), new ApiVersion(1, 0)) &&
            IsAction(candidates, nameof(ProductsController.GetAllV2), new ApiVersion(2, 0)))
        {
            return candidates.Single(api =>
                ((ControllerActionDescriptor)api.ActionDescriptor).MethodInfo.Name == nameof(ProductsController.GetAll));
        }

        throw new InvalidOperationException("Неожиданный конфликт маршрутов Swagger: " +
            string.Join(", ", candidates.Select(api => $"{api.HttpMethod} {api.RelativePath}: {api.ActionDescriptor.DisplayName}")));
    }

    private static bool IsAction(ApiDescription[] candidates, string method, ApiVersion version) =>
        candidates.Count(api => api.ActionDescriptor is ControllerActionDescriptor action &&
            action.MethodInfo.Name == method && api.GetApiVersion() == version) == 1;
}
