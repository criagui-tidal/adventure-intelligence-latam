var builder = WebApplication.CreateBuilder(args);
builder.Services.AddEndpointsApiExplorer();
builder.WebHost.ConfigureKestrel(options => options.Limits.MaxRequestBodySize = 8192);
builder.Services.AddHttpClient("planner", client =>
{
    client.BaseAddress = new Uri("http://127.0.0.1:5056/");
    client.Timeout = TimeSpan.FromSeconds(8);
});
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

foreach (var pattern in new[] { "/api/destinations", "/api/destinations/{id:long}",
    "/api/routes/{id}", "/api/routes/{id}/geojson", "/api/routes/{id}/gpx" })
    app.MapGet(pattern, Forward);
app.MapPost("/api/routes/plan", Forward);
app.MapPost("/api/agents/chat", Forward);

app.Run();

static async Task<IResult> Forward(HttpRequest request, IHttpClientFactory factory, CancellationToken ct)
{
    var path = request.Path.Value!;
    if (request.RouteValues["id"] is string id &&
        !System.Text.RegularExpressions.Regex.IsMatch(id, "^[a-f0-9]{1,64}$"))
        return Results.BadRequest(new { error = "Invalid identifier" });
    using var message = new HttpRequestMessage(new HttpMethod(request.Method), path);
    if (HttpMethods.IsPost(request.Method))
    {
        if (!request.HasJsonContentType() || request.ContentLength is null or < 1 or > 8192)
            return Results.BadRequest(new { error = "Expected bounded JSON" });
        using var buffer = new MemoryStream();
        await request.Body.CopyToAsync(buffer, ct);
        message.Content = new ByteArrayContent(buffer.ToArray());
        message.Content.Headers.ContentType = new("application/json");
    }
    try
    {
        using var response = await factory.CreateClient("planner").SendAsync(message, ct);
        return Results.Content(await response.Content.ReadAsStringAsync(ct), "application/json",
            statusCode: (int)response.StatusCode);
    }
    catch (Exception e) when (e is HttpRequestException or TaskCanceledException)
    {
        return Results.Problem(statusCode: 503, title: "Planner unavailable");
    }
}

record RoutePoint(double Longitude, double Latitude)
{
    public bool IsValid() => double.IsFinite(Longitude) && double.IsFinite(Latitude)
        && Longitude is >= -180 and <= 180 && Latitude is >= -90 and <= 90;
}
record DemoRoute(string Id, string Name, string Description, IReadOnlyList<RoutePoint> Points, string Confidence);
