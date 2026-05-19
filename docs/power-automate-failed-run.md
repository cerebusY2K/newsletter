# Power Automate run failed — quick fixes

## Error: Property 'type' must be 'AdaptiveCard'

**Cause:** Your flow uses **Post adaptive card in a chat or channel**, but the script sent plain `title` / `message` JSON.

**Fix (flow):** In the **Adaptive Card** field, use the **whole trigger body**:

```
triggerBody()
```

**Fix (script):** Use default format (already set in `.env`):

```bash
WEBHOOK_FORMAT=adaptivecard
python3 scripts/test_webhook.py
```

If your flow expects the card under a property (e.g. `card`), set:

```bash
TEAMS_CARD_FIELD=card
```

---

# Other failures

Open the **failed** run → click the **red step** → copy the **Error details** text.

## Error: message is required / null / empty

**Cause:** The Teams action is not reading `message` from the trigger.

**Fix:**

1. Edit flow → **When a HTTP request is received**
2. Paste this sample JSON and save:

```json
{
  "title": "Sample title",
  "message": "Sample message body"
}
```

3. Edit **Post message in a chat or channel**
4. In **Message**, click the field → **Expression** tab → paste:

```
triggerBody()?['message']
```

5. If there is a title/subject field:

```
triggerBody()?['title']
```

6. **Save** → run `python3 scripts/test_webhook.py` again

## Error: Unable to process template language expressions

**Cause:** Typo in the expression (wrong quotes, wrong field name).

Use exactly (single quotes inside):

```
triggerBody()?['message']
```

Not `triggerBody().message` or `triggerBody()?["Message"]` unless your schema uses `Message`.

## Error: Teams channel could not be found / invalid team

**Cause:** Channel was renamed, deleted, or flow points at wrong team.

**Fix:** Re-select **Team** and **Channel** in the Post message action → Save.

## Error: Connection / authorization / forbidden

**Fix:**

1. Flow → **Post message** step → re-authenticate the Teams connection
2. Or delete the action, add it again, sign in with an account that can post to that channel

## Error: Action 'Apply_to_each' failed

**Cause:** A loop was added on `articles` or another array that is no longer sent.

**Fix:** Remove **Apply to each** — use a single **Post message** with `triggerBody()?['message']` only.

## Error: BadRequest / invalid property on HTTP trigger

**Cause:** Strict JSON schema on the trigger rejects the body.

**Fix:** Update trigger sample schema to match (title + message only), or run test with minimal payload:

```bash
TEAMS_PAYLOAD_MINIMAL=1 python3 scripts/test_webhook.py
```

## Rebuild the flow (5 minutes)

If edits do not help, create a new flow:

1. Teams → channel → **Workflows** → **Create from blank** (or Power Automate)
2. Trigger: **When a HTTP request is received** (schema above)
3. Action: **Post message in a chat or channel** → pick team/channel → message = `triggerBody()?['message']`
4. Save → copy the new HTTP POST URL into `.env` as `TEAMS_WEBHOOK_URL`
5. Test: `python3 scripts/test_webhook.py`
