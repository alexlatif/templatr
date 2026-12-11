# Hosted catalog qualification

Two portable Harness check Metas travel with this starter. **Verify public, private and shared releases** inspects search and exact resolution for three independent accounts across templates, Metas and tools. **Verify catalog usage and replay** inspects the bound actor, edition, audience revision, quantity, idempotency and behavior after revocation. The controller and application contract are defined in the [Harness protocol README](https://github.com/alexlatif/harness/blob/prod/docs/protocol/catalog/README.md).

1. On a staging controller running the catalog protocol, sign in with three disposable accounts. Prepare a mode-0600 JSON file outside the repository. Its keys are `publisher`, `recipient`, `outsider` and `recipient_handle`. The first three hold the corresponding full Cookie header values. Keep this file local to the operator.
2. Run the capture tool below against that staging origin. It publishes disposable pointer releases, exercises each audience and returns those test editions to private access. The output contains scoped observations and receipt identifiers. Keep the evidence in a private generated Project. The public starter contains only the checks.
3. Commit reviewed evidence as `protocol/catalog-evidence.json` in the generated Project. Publish or select the two Meta references at that Project’s exact commit using the **Metas** published library, then import into its owned checkout. Each Meta runs its own frozen check on that revision. No trigger is enabled by import. Use a new capture for the next candidate.
4. For a publication pointing directly to this library repository, the starter ID is `harness-talos`. Meta references use `starters/harness-talos/protocol/access.json` and `starters/harness-talos/protocol/usage.json`. In generated Projects those paths begin with `protocol/`.

```sh
python3 protocol/capture.py --origin "$STAGING_ORIGIN" --sessions "$PRIVATE_SESSIONS_FILE" --output protocol/catalog-evidence.json
python3 protocol/verify.py access
python3 protocol/verify.py usage
```

The starter check and dedicated CI verifier also run `python3 protocol/verify.py self-test` offline using positive and negative examples. Deployment qualification requires captured controller responses. Templates and Metas carry pinned source references. Consumers obtain source through their own repository permissions and grant each installed tool independently. The usage unit here is a delivered catalog edition. Native Project generation, Meta execution, tool operation and funds settlement each have their own receipts. [Template, Meta and tool application changes](https://github.com/alexlatif/harness/blob/prod/docs/protocol/catalog/README.md#application-changes-for-a-later-protocol)
