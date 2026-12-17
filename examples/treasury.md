# Treasury and address book

Merchant **9.4.5** supports [direct sends and previews](https://www.whollycrypto.com/api/#send-transfer), [automatic sweeps](https://www.whollycrypto.com/api/#list-sweeps) and the [address book](https://www.whollycrypto.com/api/#list-addresses). Keep credentials outside source code. Each new permission starts off in Settings → API access → Treasury and address book.

## Check access and preview fees

Use `get_capabilities` to check permissions. `treasury_read` allows reading transfers and sweep settings for assigned projects. `address_book_read` covers the merchant's entire address book. Grant `address_book_manage` only if you need to change contacts or request balance checks.

This example assumes a configured client with both read grants and `treasury_preview`. Use a wallet and asset from the project's sweep list and verify the destination network independently. The amount is a string in atomic units. For a token with six decimals, 25000000 means 25 tokens. Persist the request key before queuing the preview.

```python
access = client.get_capabilities()
assets = client.list_sweeps(project_id)
addresses = client.list_addresses({"chain": "ethereum"})
preview = client.preview_transfer(project_id, {
    "transfer": {
        "wallet_id": wallet_id, "asset_id": asset_id,
        "destination_address": verified_address, "action": "send",
        "amount_atomic": "25000000", "fee_tier": "medium",
    }
}, persisted_request_key)
progress = client.get_transfer(project_id, preview["data"]["transfer_id"])
```

## Send in one request

Use a read/write credential with `treasury_read` and `treasury_send_direct` for the project. Set per-send, network fee and rolling 24-hour USD limits in Settings → API access. Optionally restrict destinations to the address book snapshot. Keep spending keys on a trusted device or backend. Never embed a shared key in an app.

Check the destination, asset, chain and amount before calling `send()`. It authorizes real funds immediately. Use the same payload shape as the preview above, omitting `mode` and `dry_run`. Persist a unique send key before submitting. For Max use `action: "sweep"` without `amount_atomic`. Optionally include top-level `maximum_fee_atomic` in the network coin's smallest units. To fund eligible token addresses, provide `native_reserve_atomic` as a string, including `"0"` for no extra reserve.

Example of a real transfer call: `sent = client.send(project_id, payload, saved_send_key)`

HTTP 202 means queued. Poll `get_transfer` with the returned `data.transfer_id`. Check activity for network confirmation. If paused, inspect `reason_code` before taking action. Only unsigned sends can be cancelled. There is no separate manual approval call. A preview is an independent simulation and cannot be promoted into a send.

Retry an interrupted action with the same credential, key and payload. After a timeout check the original transfer before taking another action.

## Automatic sweeps and saved addresses

Use `get_sweep` before `save_sweep` and `get_address` before `update_address` or `delete_address`. Pass the exact quoted `etag` from the detail response. On 412 reload and review the current settings. Use `check_sweep_gas` to preview gas without sending funds.

**Enabling an automatic sweep can spend funds immediately.** Grant `treasury_sweeps` only to a trusted service. Saving an address never authorizes or redirects an existing transfer.
