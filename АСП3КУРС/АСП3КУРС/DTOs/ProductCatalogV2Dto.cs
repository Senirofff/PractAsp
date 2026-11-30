namespace АСП3курс.DTOs;

public sealed record ProductCatalogV2Dto(
    IReadOnlyList<ProductV2Dto> Items, PaginationV2Dto Pagination);

public sealed record PaginationV2Dto(int Page, int PageSize, int TotalCount, int TotalPages);

public sealed class ProductV2Dto
{
    public ProductDetailsV2Dto Product { get; set; } = null!;
    public PricingV2Dto Pricing { get; set; } = null!;
    public AvailabilityV2Dto Availability { get; set; } = null!;
    public MedicationV2Dto Medication { get; set; } = null!;
}

public sealed record ProductDetailsV2Dto(
    int Id, string Name, ProductCategoryV2Dto Category, string? Description, string? ImageFileName);
public sealed record ProductCategoryV2Dto(int Id, string? Name);
public sealed record PricingV2Dto(decimal Value, string Currency);
public sealed record AvailabilityV2Dto(bool InStock, int Quantity);
public sealed record MedicationV2Dto(
    string? DosageForm, string? Dosage, bool RequiresPrescription, DateOnly? ExpirationDate);
