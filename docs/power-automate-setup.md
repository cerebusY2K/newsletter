# Power Automate setup (Teams not showing messages)

HTTP **202** means the webhook **trigger fired**. If nothing appears in Teams, the flow is missing a post step, posting to the wrong channel, or **failing after the trigger**.

## 1. Check run history

1. Open [make.powerautomate.com](https://make.powerautomate.com)
2. Open your flow (the one whose webhook URL is in `.env`)
3. **Run history** → open the latest run (match **Run id** printed by the script)
4. If status is **Failed**, open the red step to see the error (wrong channel, auth, empty field, etc.)

## 2. Flow must have two steps

```
When a HTTP request is received  →  Post message in a chat or channel
```

If you only have the HTTP trigger, fix the flow and **Save**.

## 3. HTTP trigger sample schema

When editing **When a HTTP request is received**, use this sample JSON so `title` and `message` are recognized:

```json
{
  "title": "Sample title",
  "message": "Sample message body"
}
```

Save the flow so the trigger schema updates.

## 4. Map the Teams action

In **Post message in a chat or channel** (or **Post card in a chat or channel**):

| Setting | Value |
|---------|--------|
| Post as | Flow bot (or your connection) |
| Team | Your team |
| Channel | Target channel |
| Message | `triggerBody()?['message']` |

Optional subject/title field (if shown):

`triggerBody()?['title']`

## 5. Turn the flow on

**Save** → ensure status is **On** (not Draft).

## 6. Run history shows Failed?

See **[power-automate-failed-run.md](./power-automate-failed-run.md)** for errors like empty message, bad expressions, channel not found, or auth issues.

## 7. Test again locally

```bash
cd /Users/pranjalvyas/Documents/Experimental/newsfeed
export $(grep -v '^#' .env | xargs)
python3 scripts/test_webhook.py
```

Then run the full digest:

```bash
python3 scripts/post_newsfeed.py
```

## Alternative: Teams Incoming Webhook (no Power Automate)

If fixing the flow is painful, add a classic **Incoming Webhook** on the channel and set in `.env`:

```bash
WEBHOOK_FORMAT=messagecard
```

The script will send a MessageCard directly to Teams.
