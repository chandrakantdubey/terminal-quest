"""Scenario and ending content, kept separate from game rules and rendering."""

from game_logic import Ending, Outcome, Scenario


def option(key: str, label: str, consequence: str, health: int, reputation: int,
           minutes: int, score: int, rolled_back: bool = False) -> Outcome:
    return Outcome(key, label, consequence, health, reputation, minutes, score, rolled_back)


SCENARIOS = (
    Scenario("triage", "Friday, 17:42 — The Pager Speaks",
             "Checkout latency is spiking. The alert says P1. The dashboard says 'all green' in a shade of green usually reserved for denial.", (
                 option("a", "Check recent deploys and the error budget", "You find the first useful clue before Slack invents six theories.", 5, 8, 7, 80),
                 option("b", "Page the whole team with 'anyone seeing this?'", "Four people reply 'yes' and one replies with a screenshot of the alert.", -2, -3, 5, 30),
                 option("c", "Restart everything; the classic ritual", "The graphs twitch. You have successfully added mystery to the incident.", -8, -8, 4, 5),
             )),
    Scenario("bad_deploy", "The Commit That Looked Fine Locally",
             "A release went out eleven minutes ago. Its author wrote 'tiny refactor' and has now gone conspicuously offline.", (
                 option("a", "Roll back the release and compare error rates", "The old version returns. The diff contains a 'temporary' feature flag from March.", 14, 10, 8, 95, True),
                 option("b", "Hot-patch forward with a reviewed one-line fix", "The fix works and gets a second pair of eyes. Friday is not the time for solo speedruns.", 10, 8, 12, 90),
                 option("c", "Ship another change directly to production", "The new deploy fixes one endpoint and introduces a creative interpretation of HTTP 500.", -16, -15, 9, -25),
             )),
    Scenario("kubernetes", "Kubernetes: The Pod Has Left the Chat",
             "Pods are crash-looping after a node pool autoscaled. Events mention failed probes, but the YAML has the emotional availability of a brick.", (
                 option("a", "Inspect events, resource limits, and readiness probes", "A memory limit is lower than the app's startup spike. You adjust it with evidence.", 12, 9, 10, 90, "k8s_debugged"),
                 option("b", "Scale replicas and drain the unhealthy node", "Traffic shifts to healthy nodes. Capacity costs more, but customers stop load-testing your patience.", 10, 6, 13, 80),
                 option("c", "Delete the namespace and see what happens", "Something happens. Kubernetes obediently deletes the thing you needed.", -25, -20, 8, -40),
             )),
    Scenario("database", "The Database Is Having a Moment",
             "Connection pools are exhausted and the primary is at 98% CPU. The database is doing its best impression of a space heater.", (
                 option("a", "Check slow queries, pool saturation, and replica lag", "You find an unindexed query storm and cap the pool before adding load.", 14, 10, 12, 100),
                 option("b", "Fail over to the healthy replica after checking lag", "Failover is uneventful. The replica catches up, which is the database equivalent of a rare compliment.", 12, 7, 15, 85),
                 option("c", "Run VACUUM FULL on the primary right now", "Locks pile up. The database has chosen this moment to become a very expensive paperweight.", -24, -18, 10, -35),
             )),
    Scenario("memory_leak", "Memory Leak, But Make It Gradual",
             "Worker RSS climbs every minute. The heap profile points at a cache with no eviction policy, also known as 'infinite optimism'.", (
                 option("a", "Capture a heap profile, cap the cache, then recycle workers", "You stop the growth, confirm the leak, and schedule a proper fix after the incident.", 12, 8, 11, 90),
                 option("b", "Add memory and autoscale with an alert", "The service gets breathing room and a guardrail. Your cloud bill develops a subplot.", 7, 4, 9, 65),
                 option("c", "Disable the health check so workers stop restarting", "The dashboard is calmer because it has stopped asking questions.", -22, -16, 7, -30),
             )),
    Scenario("dns", "DNS: It Was DNS, Until It Wasn't",
             "One region cannot resolve the API hostname. Someone suggests flushing every resolver, including the one in the coffee machine.", (
                 option("a", "Check authoritative records, TTLs, and resolver errors", "A stale record is isolated. You lower TTL only after checking the blast radius.", 12, 9, 10, 90),
                 option("b", "Shift traffic to the healthy region while DNS converges", "Users get a longer route, but their requests arrive. Geography remains undefeated.", 9, 6, 12, 75),
                 option("c", "Change nameservers and hope propagation is fast", "Propagation is not fast. It has taken the weekend off without telling you.", -20, -18, 10, -30),
             )),
    Scenario("certificate", "The Certificate Expired at 17:00",
             "TLS handshakes fail for a public endpoint. The renewal job is green, because it renewed a certificate for the staging hostname.", (
                 option("a", "Issue the correct cert, verify the chain, and reload safely", "The chain validates end-to-end. You add hostname checks to renewal; future-you sends thanks.", 14, 10, 12, 95),
                 option("b", "Route around the endpoint and renew after traffic recovers", "The workaround buys time without downgrading security. The security team keeps both eyebrows.", 8, 7, 10, 75),
                 option("c", "Disable TLS verification to get things moving", "It moves. So does the risk profile, directly into a meeting with Security.", -25, -25, 6, -45),
             )),
    Scenario("queue", "The Queue Is Now a Historical Archive",
             "Background jobs are eight hours behind. Retries are multiplying faster than the original messages.", (
                 option("a", "Pause noisy retries, inspect poison messages, then drain", "The backlog starts shrinking and dead-letter counts become useful again.", 11, 8, 12, 85),
                 option("b", "Increase workers gradually while watching downstream limits", "Throughput improves without turning the database into a second incident.", 9, 6, 13, 75),
                 option("c", "Purge the queue; nobody likes waiting", "The graph is beautiful. The missing invoices are less beautiful.", -20, -20, 5, -35),
             )),
    Scenario("disk", "Disk Pressure: The Logs Have Become the Product",
             "A node is at 99% disk. Container logs include full request bodies and, somehow, a 4K copy of the same stack trace.", (
                 option("a", "Rotate and compress logs, then expand the volume", "Space returns and the retention policy gains an actual number.", 10, 8, 10, 80),
                 option("b", "Move traffic off the node and clean known temp files", "You avoid deleting state and buy time for a safer storage fix.", 8, 7, 9, 75),
                 option("c", "rm -rf the largest directories until the alert clears", "The alert clears. So does a directory containing a few things production used.", -28, -24, 6, -45),
             )),
    Scenario("cache", "Cache Stampede: Everyone Wants the Same Thing",
             "A popular key expired and every app instance recomputed it at once. The cache is empty; the origin is now a support group.", (
                 option("a", "Add request coalescing and staggered refresh", "One request rebuilds the key while the rest wait politely. A tiny miracle.", 12, 9, 11, 90),
                 option("b", "Warm the hot keys and temporarily serve stale data", "The origin recovers while users see data that is seconds old, not a spinning wheel.", 9, 7, 10, 80),
                 option("c", "Disable the cache to simplify the system", "It is simpler now: one overwhelmed origin and a very consistent error page.", -24, -20, 7, -40),
             )),
)


ENDINGS = {
    "heroic_recovery": Ending("heroic_recovery", "A Boring, Beautiful Recovery", "All ten incidents are contained, the key services are healthy, and the postmortem has owners instead of vibes. You may now close your laptop with both hands.", "S"),
    "rollback_victory": Ending("rollback_victory", "Rollback: The Greatest Feature", "The risky release is gone and the service is stable enough to let the team breathe. The rollback procedure gets promoted from tribal knowledge to an actual document.", "A"),
    "stable_enough": Ending("stable_enough", "Production Is Up-ish", "The critical paths work and customers can check out. There are follow-up tickets, but none are titled 'rebuild the platform from scratch'.", "B"),
    "monday_problem": Ending("monday_problem", "A Problem for Monday (Probably)", "The service limps along with a suspicious number of temporary mitigations. You leave a detailed handoff and mute exactly one channel.", "C"),
    "time_expired": Ending("time_expired", "Friday Ran Out First", "The clock hit zero before production recovered. A responsible handoff beats a midnight guess, so you page the next on-call with notes and links.", "D"),
    "service_down": Ending("service_down", "The Outage Has Achieved Sentience", "Health hit zero. The incident channel is now mostly screenshots of dashboards and one person asking if the status page is also down.", "F"),
    "reputation_burned": Ending("reputation_burned", "The Postmortem Has a Calendar Invite", "Your reputation meter bottomed out after a few high-confidence experiments. The team will recover; the phrase 'just one quick change' may take longer.", "F"),
}
