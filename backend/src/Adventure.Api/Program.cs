using System.Globalization;
using System.Text;
using System.Text.Json;
using System.Xml;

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
app.MapGet("/api/routes/demo/gpx", () =>
{
    var settings = new XmlWriterSettings { Encoding = new UTF8Encoding(false), Indent = true, OmitXmlDeclaration = false };
    using var stream = new MemoryStream();
    using (var writer = XmlWriter.Create(stream, settings))
    {
        writer.WriteStartDocument();
        writer.WriteStartElement("gpx", "http://www.topografix.com/GPX/1/1");
        writer.WriteAttributeString("version", "1.1");
        writer.WriteAttributeString("creator", "Adventure Intelligence LATAM Demo");
        writer.WriteStartElement("metadata");
        writer.WriteElementString("name", demo.Name);
        writer.WriteElementString("desc", demo.Description);
        writer.WriteEndElement();
        writer.WriteStartElement("trk");
        writer.WriteElementString("name", demo.Name);
        writer.WriteStartElement("trkseg");
        foreach (var p in demo.Points)
        {
            if (!p.IsValid()) return Results.Problem("Invalid coordinates.");
            writer.WriteStartElement("trkpt");
            writer.WriteAttributeString("lat", p.Latitude.ToString("G17", CultureInfo.InvariantCulture));
            writer.WriteAttributeString("lon", p.Longitude.ToString("G17", CultureInfo.InvariantCulture));
            writer.WriteEndElement();
        }
        writer.WriteEndElement();
        writer.WriteEndElement();
        writer.WriteEndElement();
        writer.WriteEndDocument();
    }
    return Results.File(stream.ToArray(), "application/gpx+xml", "antioquia-demo-NOT-FOR-NAVIGATION.gpx");
});

app.Run();

record RoutePoint(double Longitude, double Latitude)
{
    public bool IsValid() => double.IsFinite(Longitude) && double.IsFinite(Latitude)
        && Longitude is >= -180 and <= 180 && Latitude is >= -90 and <= 90;
}
record DemoRoute(string Id, string Name, string Description, IReadOnlyList<RoutePoint> Points, string Confidence);
