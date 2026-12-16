# tapp-relay

Opens TikTok pages from a server **in Indonesia** for the `submission-check` bot. TikTok hides some videos from
foreign IPs (statusCode `10231` cross_border_violation), and Supabase Edge Functions run outside Indonesia
(Sydney, Singapore, Frankfurt all get blocked). From Jakarta the same page loads normally.

Bot order for a TikTok clip: direct read → **relay (Jakarta)** → tikwm.com → "cek manual".

| Route | What |
|---|---|
| `GET /` | health: `{ ok: true, secret: true }` |
| `GET /tiktok?url=<tiktok url>` | the page HTML; header `x-relay-secret` required; TikTok hosts only (not an open proxy) |

Node 20+, no dependencies. Env: `RELAY_SECRET` (required), `PORT` (default 8080).

## Deploy: Google Cloud Run, Jakarta (`asia-southeast2`)
Free tier covers this easily (a few hundred requests a day). Needs a Google Cloud project with billing on.

```bash
# from the repo root, in Cloud Shell or with gcloud logged in
gcloud run deploy tapp-relay --source relay --region asia-southeast2 \
  --allow-unauthenticated --memory 256Mi --max-instances 2 \
  --set-env-vars RELAY_SECRET=<random string, e.g. from: openssl rand -hex 24>
```
`--allow-unauthenticated` only opens the health route; `/tiktok` still needs the secret.

## Deploy: any Indonesian VPS (IDCloudHost, Biznet Gio, …)
```bash
docker build -t tapp-relay relay/
docker run -d --restart=always -p 80:8080 -e RELAY_SECRET=<same random string> tapp-relay
```
Put HTTPS in front (Caddy: `caddy reverse-proxy --from relay.yourdomain --to :80`).

## Connect the bot
Supabase → Edge Functions → Secrets:
- `RELAY_URL` = the Cloud Run / VPS address (e.g. `https://tapp-relay-xxxx.asia-southeast2.run.app`)
- `RELAY_SECRET` = the same random string

Without these two secrets the bot skips the relay and goes straight to tikwm.
