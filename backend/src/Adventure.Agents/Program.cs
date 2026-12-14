using System.Text.Json;
using System.Text.RegularExpressions;
using Azure.AI.Projects;
using Azure.Identity;
using Microsoft.Agents.AI;
using Microsoft.Extensions.AI;

if (args.Length != 1 || !Regex.IsMatch(args[0], @"\A[a-f0-9]{64}\z"))
{
    Console.Error.WriteLine("Pass a local preview ID. Offline unless ENABLE_PAID_BRIEF=yes.");
    return 2;
}

using var http = new HttpClient(new HttpClientHandler { AllowAutoRedirect = false })
{
    Timeout = TimeSpan.FromSeconds(5), MaxResponseContentBufferSize = 2_000_000
};
using var route = JsonDocument.Parse(await http.GetStringAsync("http://127.0.0.1:5056/api/routes/" + args[0]));
var root = route.RootElement;
var evidence = root.GetProperty("evidence");
var facts = JsonSerializer.Serialize(new
{
    batch = evidence.GetProperty("batch").GetString(),
    source = evidence.GetProperty("source").GetString(),
    license = evidence.GetProperty("license").GetString(),
    retrieved = evidence.GetProperty("retrieved_at").GetString(),
    km = root.GetProperty("km").GetDouble(),
    days = root.GetProperty("itinerary").GetArrayLength(),
    confidence = "unverified",
    navigation = false
});
Console.WriteLine(facts);
if (Environment.GetEnvironmentVariable("ENABLE_PAID_BRIEF") != "yes") return 0;
var endpoint = new Uri(Environment.GetEnvironmentVariable("FOUNDRY_PROJECT_ENDPOINT") ?? "");
var model = Environment.GetEnvironmentVariable("FOUNDRY_MODEL");
if (endpoint.Scheme != "https" || !endpoint.Host.EndsWith(".services.ai.azure.com", StringComparison.OrdinalIgnoreCase)
    || !endpoint.AbsolutePath.StartsWith("/api/projects/", StringComparison.Ordinal)
    || string.IsNullOrWhiteSpace(model)) return 2;
var prompt = await File.ReadAllTextAsync(Path.Combine(AppContext.BaseDirectory, "brief.md"));
bool consulted = false;
string ReadEvidence()
{
    consulted = true;
    return facts;
}
AIAgent agent = new AIProjectClient(endpoint, new DefaultAzureCredential())
    .AsAIAgent(model: model, instructions: prompt, name: "RouteBrief",
        tools: [AIFunctionFactory.Create((Func<string>)ReadEvidence, name: "read_route_evidence")]);
using var timeout = new CancellationTokenSource(TimeSpan.FromSeconds(30));
var answer = await agent.RunAsync("Summarize this local preview.", cancellationToken: timeout.Token);
if (!consulted) return 3;
Console.WriteLine("Unverified AI draft for review only. Never navigate on this preview.");
Console.WriteLine(answer.Text);
return 0;
