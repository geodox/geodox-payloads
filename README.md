# geodox-payloads

[PS5 Payload Manager](https://github.com/itsPLK/ps5-payload-manager) source for geodox's PS5 payloads.

| Payload | What it does |
| :--- | :--- |
| [Welcome Hub Bridge](https://github.com/geodox/ps5-wh-widgets) | Custom native-backed widgets in the PS5 Welcome Hub. |
| [ps5-discord-ng](https://github.com/geodox/ps5-discord-ng) | Discord Game Base voice chat without PSN, plus native 1080p60 Go Live. |

## Add this source

1. Open Payload Manager, then **Settings** (gear icon) > **Manage Sources**.
2. Choose **Add Source**, paste this URL, then press **Add**:

   ```text
   https://raw.githubusercontent.com/geodox/geodox-payloads/main/repo.json
   ```

3. Install the payloads from the **geodox** source.

## Update an entry after a release

```sh
python tools/release.py <payload-id> <tag>
```

The script downloads the release asset, checks it against GitHub's digest, and
writes the entry's URL, version, date and SHA-256 into [`repo.json`](repo.json).
Payload IDs are `wh-bridge` and `ps5-discord-ng`. Commit and push `repo.json`
afterward: Payload Manager reads it from `main`.
