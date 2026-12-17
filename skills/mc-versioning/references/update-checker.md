# Update checker implementations

Verify endpoints against the current API docs before shipping; APIs change.

## Endpoints

| Source | Endpoint (GET) | Latest version field |
|---|---|---|
| Modrinth | `https://api.modrinth.com/v2/project/{id-or-slug}/version?loaders=["paper"]&game_versions=["<mc>"]&include_changelog=false` | first element `.version_number` (list is newest first; filter `version_type == "release"`) |
| Hangar | `https://hangar.papermc.io/api/v1/projects/{slug}/latestrelease` | plain-text response body |
| SpigotMC | `https://api.spigotmc.org/legacy/update.php?resource={resourceId}` | plain-text response body |
| SpigotMC via Spiget | `https://api.spiget.org/v2/resources/{resourceId}/versions/latest` | `.name` |
| GitHub | `https://api.github.com/repos/{owner}/{repo}/releases/latest` | `.tag_name` (strip leading `v`) |

Modrinth requires a descriptive User-Agent (`owner/project/version (contact)`); generic library agents get blocked. Its limit is 300 requests per minute per IP. The `[`, `]` and `"` in the query must be URL-encoded (`loaders=%5B%22paper%22%5D`), or `URI.create` throws. Send a User-Agent to the SpigotMC endpoints too; they sit behind bot protection. GitHub unauthenticated limit is 60 requests/hour per IP, which is fine for startup checks only.

## Platform-neutral core (Java 11+ HttpClient)

```java
public final class UpdateChecker {
    private static final HttpClient HTTP = HttpClient.newBuilder()
            .connectTimeout(Duration.ofSeconds(5)).followRedirects(HttpClient.Redirect.NORMAL).build();

    private final String currentVersion;
    private final URI endpoint;
    private final String userAgent;
    private volatile String latestVersion;

    public UpdateChecker(String currentVersion, URI endpoint, String userAgent) {
        this.currentVersion = currentVersion; this.endpoint = endpoint; this.userAgent = userAgent;
    }

    /** Call off the main thread. */
    public CompletableFuture<Optional<String>> check(Function<String, String> extractVersion) {
        HttpRequest req = HttpRequest.newBuilder(endpoint)
                .timeout(Duration.ofSeconds(5)).header("User-Agent", userAgent).GET().build();
        return HTTP.sendAsync(req, HttpResponse.BodyHandlers.ofString())
                .thenApply(res -> res.statusCode() == 200 ? extractVersion.apply(res.body().trim()) : null)
                .thenApply(latest -> {
                    latestVersion = latest;
                    return latest != null && SemVer.compare(latest, currentVersion) > 0
                            ? Optional.of(latest) : Optional.<String>empty();
                })
                .exceptionally(ex -> Optional.empty());
    }

    public String latestVersion() { return latestVersion; }
}
```

Minimal semantic comparison (handles `1.2`, `1.2.3`, `v1.2.3`, ignores build metadata; a pre-release like `1.2.3-beta` is lower than `1.2.3`):
```java
final class SemVer {
    static int compare(String a, String b) {
        String[] pa = clean(a).split("-", 2), pb = clean(b).split("-", 2);
        String[] na = pa[0].split("\\."), nb = pb[0].split("\\.");
        for (int i = 0; i < Math.max(na.length, nb.length); i++) {
            int x = i < na.length ? parse(na[i]) : 0, y = i < nb.length ? parse(nb[i]) : 0;
            if (x != y) return Integer.compare(x, y);
        }
        if (pa.length == 1 && pb.length > 1) return 1;
        if (pa.length > 1 && pb.length == 1) return -1;
        return pa.length > 1 ? pa[1].compareTo(pb[1]) : 0;
    }
    private static String clean(String v) { v = v.trim(); v = v.startsWith("v") ? v.substring(1) : v; int p = v.indexOf('+'); return p >= 0 ? v.substring(0, p) : v; }
    private static int parse(String s) { try { return Integer.parseInt(s.replaceAll("\\D.*", "")); } catch (NumberFormatException e) { return 0; } }
}
```
For JSON parsing use Gson (provided by Bukkit/Paper/Velocity/Minecraft); do not shade another JSON library.

## Bukkit / Paper wiring

```java
// onEnable
if (getConfig().getBoolean("update-checker.enabled", true)) {
    UpdateChecker checker = new UpdateChecker(getPluginMeta().getVersion(), // getDescription().getVersion() on Spigot
            URI.create("https://api.modrinth.com/v2/project/<slug>/version"),
            "<owner>/<project>/" + getPluginMeta().getVersion());
    checker.check(body -> JsonParser.parseString(body).getAsJsonArray().asList().stream()
                    .map(JsonElement::getAsJsonObject)
                    .filter(o -> "release".equals(o.get("version_type").getAsString()))
                    .map(o -> o.get("version_number").getAsString())
                    .findFirst().orElse(null))
           .thenAccept(newer -> newer.ifPresent(v -> getLogger().info("Update available: " + v)));
    getServer().getPluginManager().registerEvents(new UpdateNotifyListener(checker), this);
}
```
Join listener: if `player.hasPermission("<plugin>.update.notify")` and a newer version is known, send a message (event runs on main thread; no HTTP call here).

Folia: `HttpClient.sendAsync` is already off-thread; message players via `player.getScheduler().run(...)`.

## Velocity / BungeeCord

Same core; trigger in `ProxyInitializeEvent` / `onEnable`. Notify on `PostLoginEvent` with permission check.

## Fabric / NeoForge

Same core; trigger on `ServerLifecycleEvents.SERVER_STARTED` / `ServerStartedEvent`. Notify ops on join. Client mods: show a toast or a line on the title screen; respect a config toggle. Modrinth `loaders=["fabric"]` / `["neoforge"]`.

## Minestom

Trigger after `server.start`; log to console; notify on `PlayerSpawnEvent` for operators.
