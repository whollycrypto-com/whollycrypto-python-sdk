# Merchant workspace

Use a merchant client on a trusted device or server with Wholly Crypto 9.4.3 or later. Never ship a shared secret in an app. A user can connect with their API URL and key and keep a nickname locally. MCP can stay off.

Call `get_capabilities` and `list_projects` first. Read `data` and increase `offset` by `limit` while `pagination.has_more` is true. Do this for `list_stores` per project too. An empty list is valid. Use the UUIDs from these lists, including for paused records.

## Example

Assume a configured client, a selected project UUID and an editable form. Read the selected project's `data.permissions.manage_workspace` before offering an edit. Capture the ETag immediately on a dedicated client when opening the form. The save step uses the original tag, the approved name and your user's confirmation.

```python
capabilities = client.get_capabilities()
first_page = client.list_projects({"limit": 100})
stores = client.list_stores(project_id)

project = client.get_project(project_id)
response = client.last_response
etag = response.header("ETag") if response else None
if not etag:
    raise RuntimeError("Reload the project before saving.")
# Keep the original tag with the form. Only run this after explicit approval.
if approved and project["data"]["permissions"]["manage_workspace"]:
    client.update_project(project_id, {"name": new_name}, if_match=etag)
```

On HTTP 412 reload and review the new settings before saving again. Keep each ETag, including quotes, with its own project, store or payment asset selection. Enabling **Workspace administration** on a read/write key allows `create_project`, `create_store`, `update_project`, `update_store`, `cancel_invoice` and `resend_delivery`. Use the same idempotency key and identical request on retries of creates, cancellation and resend. Cancelling never refunds funds.

## Sales and delivery tracking

Use `get_overview` with `from` inclusive and `to` exclusive in RFC 3339, an IANA `timezone` and a `basis` of `created_at` or `settled_at`. Keep decimal strings per currency. The invoice value and received assets can differ.

Start `list_project_payments` with `cursor=0`. Apply rows in ascending `change_cursor` order, updating by `payment_id`, reversing prior contributions when `counts_towards_received` becomes false. Commit each page before storing `next_cursor` per project and filter set. See the [API reference](https://www.whollycrypto.com/api/#list-projects).

Use `list_deliveries` with `status=failed` to investigate callbacks. Correct the receiver before requesting a resend. A queued retry preserves the event ID. Check the new delivery ID for the HTTP result.
