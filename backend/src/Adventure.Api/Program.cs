var builder = WebApplication.CreateBuilder(args);
builder.Services.AddEndpointsApiExplorer();
var app = builder.Build();

app.MapGet("/health", () => Results.Ok(new { status = "healthy", service = "adventure-api" }));

// Synthetic educational sample; not a calculated or navigation-safe road track.
var demo = new DemoRoute(
    "antioquia-demo",
    "Antioquia demonstration route",
    "Synthetic coordinates for API contract testing; not a rideable GPX route.",
    [
        new RoutePoint(-75.5812, 6.2442),
        new RoutePoint(-75.5710, 6.2560),
        new RoutePoint(-75.5600, 6.2690)
    ],
    "demo-only");

app.MapGet("/api/routes/demo", () => Results.Ok(demo));
app.MapGet("/api/routes/demo/geojson", () =>
{
    var geometry = new
    {
        type = "FeatureCollection",
        features = new[] {
            new {
                type = "Feature",
                geometry = new {
                    type = "LineString",
                    coordinates = demo.Points.Select(p => new[] { p.Longitude, p.Latitude }).ToArray()
                },
                properties = new { id = demo.Id, name = demo.Name, confidence = demo.Confidence, navigationSafe = false }
            }
        }
    };
    return Results.Json(geometry);
});
app.MapGet("/api/routes/demo/gpx", () => Results.Problem(
    statusCode: 409, title: "Unverified geometry", detail: "Synthetic tracks cannot be exported."));

app.Run();

record RoutePoint(double Longitude, double Latitude)
{
    public bool IsValid() => double.IsFinite(Longitude) && double.IsFinite(Latitude)
        && Longitude is >= -180 and <= 180 && Latitude is >= -90 and <= 90;
}
record DemoRoute(string Id, string Name, string Description, IReadOnlyList<RoutePoint> Points, string Confidence);
