# Changelog

## 2.8.0 - 2026-12-17

- Support 17 treasury and address book routes for Wholly Crypto 9.4.5. Use `send()` for a single authorized send, or preview without spending. Track transfers, configure sweeps and manage destinations with independent permissions.
- Direct sends require an explicitly granted key with USD limits. No key receives this permission automatically.
- Add 14 merchant workspace operations for Wholly Crypto 9.4.3, including discovery, reports, payment changes and delivery retries. Project, store and payment asset edits accept a conditional ETag.

## 2.7.0 - 2026-10-06

- Add a separate Marketplace client for merchant 8.0.0: 45 scoped routes for vendors, allocations, protected balances, payout approval, policies and signed events.
- Exact decimal/atomic strings, explicit retry keys and project scope on every request. Existing Merchant and Operator clients keep their contracts.
- Include inert multi-vendor invoice/payout examples and a signed Marketplace webhook receiver with duplicate-handling guidance.
## 2.6.0 - 2026-10-01

- Add a separate OperatorClient for the opt-in Operator API in Wholly Crypto 7.4.0: merchant/user onboarding, invitations, local credits, projects/stores, reporting and scoped credentials.
- Add token-only invitation acceptance, explicit write retry keys, public route fixtures and signed lifecycle webhook examples. Ordinary merchant and invoice callbacks remain compatible.
- Document permissions, tenant boundaries, one-time secrets and uncertain request recovery. Minimum supported runtimes are unchanged.

## 2.5.0 - 2026-09-20

- Document merchant 5.6.0 store-specific checkout/API domains and unchanged signed callback links on retry.
- Support checkout `show_project_name` and `show_store_name` appearance controls; Node includes typed fields.
- Preserve decimal precision, idempotency, signing and supported runtime versions.

## 2.4.0 - 2026-09-16

- Safe actionable invoice error summaries for scanner, wallet and rate prerequisites.
- Add `details` and `payment_method_issues`; raw remote text stays out of default logs.
- Document merchant 5.5.0 receive readiness. Python 3.10+ and API/idempotency compatibility retained.


## 2.3.1 - 2026-09-16

- Refresh the merchant 5.4.0 contract: invoice selections ignore inactive/unaccepted choices, use store defaults when nothing matches, and include all active assets for chain-only selections.
- Explain chain-specific readiness diagnostics and private API error access. Preserve exact amounts, idempotency, ambiguity rejection and all notification behavior.

## 2.3.0 - 2026-09-15

- Add chain-scoped `asset_tickers` invoice examples for merchant 5.3.0+. Keep UUID selections for backward compatibility and ambiguous symbols.
- Refresh the public API fixtures and document where to copy a store's chain/ticker selection. Transport and notification behavior is unchanged.

## 2.2.0 - 2026-09-15

- Document per-invoice chain/asset selection for merchant 5.1.0+, including separate Bitcoin Lightning selection.
- Refresh public API request fixtures and verify exact JSON lists and idempotent retries. Omitted selections retain existing behavior.

## 2.1.0 - 2026-09-14

- Support merchant 4.1.0 rich IPN/webhook payload version 2, including signed event identity and project/store scope. Retained legacy events remain supported.
- Add paginated invoice payment-history reads, with exact amounts, rail/asset identifiers and invalidated observations.
- Update receiver examples to compare invoice-state fields when deduplicating a revision, so separate events at the same sequence are accepted. Reject wrong signed project scope and conflicting state.
- Document locked rates versus advisory market snapshots, tolerance, confirmation handling, truncation, privacy and safe fulfilment. Refresh every public API fixture and callback example.

## 2.0.0 - 2026-09-14

- Target merchant 4.0.0: invoice responses use `invoice_id`, matching IPN/webhooks; `public_id` is removed by the server. Update custom response readers before upgrading the merchant.
- Refresh all request/response fixtures, create/list examples and history documentation. Python 3.10+ support and callback verification are unchanged.

- Explain IPN versus webhook selection and secrets, all invoice statuses and the complete callback body.
- Add callback setup/worker guidance and a verified JSON sample in examples, with links to the live documentation.
- Show string casts for amount variables and explain why floating-point calculations lose precision.


## 1.0.1 - 2026-09-14

- Document manual ZIP installation without pip, build tools or third-party packages.
- Add examples for a copied local package and an intact SDK folder, including direct `whollycrypto.Client(...)` usage.
- Test manual loading in fresh Python processes without site-packages or package metadata, including invoice precision and webhook verification.
- No API, request encoding, invoice idempotency or callback-signature changes. Still targets merchant API v1, tested against merchant 3.5.0.

## 1.0.0 - 2026-09-13

- Initial Python 3.10+ SDK for all 17 merchant API v1 endpoints, tested against merchant 3.5.0.
- Exact decimal strings/Decimal support, preserved response envelopes and large integers.
- Explicit invoice idempotency, deterministic body encoding and bounded opt-in safe retries.
- HTTPS connection reuse, certificate verification, bounded responses and quota headers.
- Separate token-free public checkout reader, preserving Lightning and chain payment fields.
- IPN/webhook verification, replay-aware durable SQLite inbox example and typed exceptions.
- MIT license, type information and no third-party runtime dependencies.
- 31 isolated tests pass on Python 3.10, 3.12 and 3.14; all public API contract fixtures match.
