"""Public merchant API v1. Methods preserve the complete response envelope."""

from __future__ import annotations

import secrets
from typing import Any, Iterator, Mapping, NoReturn, SupportsIndex
from uuid import UUID

from ._client import JSONClient
from ._validation import decimal_string, uuid_path
from .exceptions import InvalidResponseError, ValidationError
from .http import Transport
from .models import Options, Response


class Client:
    def __init__(
        self,
        base_url: str,
        api_token: str,
        *,
        options: Options | None = None,
        transport: Transport | None = None,
    ):
        if api_token is None:
            raise ValidationError("Configure a merchant API token.")
        self._http = JSONClient(base_url, api_token, options, transport)

    def __repr__(self) -> str:
        return "Client(" + repr(self._http) + ")"

    def __reduce_ex__(self, protocol: SupportsIndex) -> NoReturn:
        raise TypeError("API clients containing credentials must not be pickled.")

    def __enter__(self) -> Client:
        return self

    def __exit__(self, *exc) -> None:
        self.close()

    def close(self) -> None:
        """Close the owned transport. Injected transports remain caller-owned."""
        self._http.close()

    @property
    def last_response(self) -> Response | None:
        return self._http.last_response

    @staticmethod
    def new_idempotency_key() -> str:
        """Generate once; persist with the original invoice payload before sending."""
        return secrets.token_hex(24)

    def service_info(self) -> dict[str, Any]:
        return self._http.request("GET", "/", authenticated=False)

    def health(self) -> dict[str, Any]:
        return self._http.request("GET", "/healthz", authenticated=False)

    def create_invoice(
        self, project_id: str | UUID, store_id: str | UUID, invoice: Mapping[str, Any], idempotency_key: str
    ) -> dict[str, Any]:
        if not isinstance(invoice, Mapping):
            raise ValidationError("invoice must be a mapping.")
        payload = dict(invoice)
        payload["amount"] = decimal_string(payload.get("amount"), "amount")
        for field in ("exchange_rate_spread_percent", "underpayment_tolerance_percent"):
            if payload.get(field) is not None:
                payload[field] = decimal_string(payload[field], field)
        for field in ("metadata", "checkout_appearance"):
            if payload.get(field) is not None and not isinstance(payload[field], Mapping):
                raise ValidationError(field + " must be a JSON object, not a list.")
        if idempotency_key is None:
            raise ValidationError("Invoice creation requires an explicit, persisted idempotency key.")
        return self._http.request(
            "POST",
            self._store(project_id, store_id) + "/invoices",
            data=payload,
            idempotency_key=idempotency_key,
        )

    def get_invoice(self, project_id: str | UUID, public_invoice_id: str | UUID) -> dict[str, Any]:
        return self._http.request(
            "GET", self._project(project_id) + "/invoices/" + uuid_path(public_invoice_id)
        )

    def list_invoice_payments(
        self, project_id: str | UUID, invoice_id: str | UUID, filters: Mapping[str, Any] | None = None
    ) -> dict[str, Any]:
        """Current observations; filters: payment_method_id, limit (1–100), offset (0–1,000,000)."""
        return self._http.request(
            "GET", self._project(project_id) + "/invoices/" + uuid_path(invoice_id) + "/payments", filters
        )

    def list_transfers(self, project_id: str | UUID, filters: Mapping[str, Any] | None = None) -> dict[str, Any]:
        return self._http.request("GET", self._project(project_id) + "/treasury/transfers", filters)

    def preview_transfer(self, project_id: str | UUID, payload: Mapping[str, Any], idempotency_key: str) -> dict[str, Any]:
        if not isinstance(idempotency_key, str):
            raise ValidationError("An explicit idempotency key is required.")
        if (payload.get("mode", "preview") != "preview" or
                payload.get("transfer", {}).get("dry_run", True) is not True):
            raise ValidationError("Conflicting transfer mode.")
        body = {**payload, "mode": "preview"}
        return self._http.request("POST", self._project(project_id) + "/treasury/transfers", data=body, idempotency_key=idempotency_key)

    def send(self, project_id: str | UUID, payload: Mapping[str, Any], idempotency_key: str) -> dict[str, Any]:
        if not isinstance(idempotency_key, str):
            raise ValidationError("An explicit idempotency key is required.")
        if (payload.get("mode", "direct") != "direct" or
                payload.get("transfer", {}).get("dry_run", False) is not False):
            raise ValidationError("Conflicting transfer mode.")
        body = {**payload, "mode": "direct"}
        return self._http.request("POST", self._project(project_id) + "/treasury/transfers", data=body, idempotency_key=idempotency_key)

    def get_transfer(self, project_id: str | UUID, transfer_id: str | UUID) -> dict[str, Any]:
        return self._http.request("GET", self._project(project_id) + "/treasury/transfers/" + uuid_path(transfer_id))

    def cancel_transfer(self, project_id: str | UUID, transfer_id: str | UUID, idempotency_key: str) -> dict[str, Any]:
        if not isinstance(idempotency_key, str):
            raise ValidationError("An explicit idempotency key is required.")
        return self._http.request("POST", self._project(project_id) + "/treasury/transfers/" + uuid_path(transfer_id) + "/cancel", data={}, idempotency_key=idempotency_key)

    def transfer_activity(self, project_id: str | UUID, filters: Mapping[str, Any] | None = None) -> dict[str, Any]:
        return self._http.request("GET", self._project(project_id) + "/treasury/activity", filters)

    def get_activity_intent(self, project_id: str | UUID, intent_id: str | UUID) -> dict[str, Any]:
        return self._http.request("GET", self._project(project_id) + "/treasury/activity/" + uuid_path(intent_id))

    def list_sweeps(self, project_id: str | UUID) -> dict[str, Any]:
        return self._http.request("GET", self._project(project_id) + "/treasury/sweeps")

    def get_sweep(self, project_id: str | UUID, asset_id: str | UUID) -> dict[str, Any]:
        return self._http.request("GET", self._project(project_id) + "/treasury/sweeps/" + uuid_path(asset_id))

    def save_sweep(self, project_id: str | UUID, asset_id: str | UUID, payload: Mapping[str, Any], if_match: str) -> dict[str, Any]:
        return self._http.request("PUT", self._project(project_id) + "/treasury/sweeps/" + uuid_path(asset_id), data=payload, if_match=if_match)

    def check_sweep_gas(self, project_id: str | UUID, asset_id: str | UUID, payload: Mapping[str, Any]) -> dict[str, Any]:
        return self._http.request("POST", self._project(project_id) + "/treasury/sweeps/" + uuid_path(asset_id) + "/gas-check", data=payload)

    def list_addresses(self, filters: Mapping[str, Any] | None = None) -> dict[str, Any]:
        return self._http.request("GET", "/v1/address-book", filters)

    def create_address(self, payload: Mapping[str, Any], idempotency_key: str) -> dict[str, Any]:
        if not isinstance(idempotency_key, str):
            raise ValidationError("An explicit idempotency key is required.")
        return self._http.request("POST", "/v1/address-book", data=payload, idempotency_key=idempotency_key)

    def get_address(self, entry_id: str | UUID) -> dict[str, Any]:
        return self._http.request("GET", "/v1/address-book/" + uuid_path(entry_id))

    def update_address(self, entry_id: str | UUID, payload: Mapping[str, Any], if_match: str) -> dict[str, Any]:
        return self._http.request("PUT", "/v1/address-book/" + uuid_path(entry_id), data=payload, if_match=if_match)

    def delete_address(self, entry_id: str | UUID, if_match: str) -> dict[str, Any]:
        return self._http.request("DELETE", "/v1/address-book/" + uuid_path(entry_id), if_match=if_match)

    def address_balances(self, entry_id: str | UUID, filters: Mapping[str, Any] | None = None) -> dict[str, Any]:
        return self._http.request("GET", "/v1/address-book/" + uuid_path(entry_id) + "/balances", filters)

    def refresh_address(self, entry_id: str | UUID) -> dict[str, Any]:
        return self._http.request("POST", "/v1/address-book/" + uuid_path(entry_id) + "/refresh", data={})

    def list_projects(self, filters: Mapping[str, Any] | None = None) -> dict[str, Any]:
        return self._http.request("GET", "/v1/projects", filters)

    def list_stores(self, project_id: str | UUID, filters: Mapping[str, Any] | None = None) -> dict[str, Any]:
        return self._http.request("GET", self._project(project_id) + "/stores", filters)

    def get_capabilities(self) -> dict[str, Any]:
        return self._http.request("GET", "/v1/capabilities")

    def get_project(self, project_id: str | UUID) -> dict[str, Any]:
        return self._http.request("GET", self._project(project_id))

    def create_project(self, settings: Mapping[str, Any], idempotency_key: str) -> dict[str, Any]:
        if not isinstance(idempotency_key, str):
            raise ValidationError("An explicit idempotency key is required.")
        return self._http.request("POST", "/v1/projects", data=settings, idempotency_key=idempotency_key)

    def update_project(self, project_id: str | UUID, settings: Mapping[str, Any], *, if_match: str | None = None) -> dict[str, Any]:
        return self._http.request("PATCH", self._project(project_id), data=settings, if_match=if_match)

    def get_store(self, project_id: str | UUID, store_id: str | UUID) -> dict[str, Any]:
        return self._http.request("GET", self._store(project_id, store_id))

    def create_store(self, project_id: str | UUID, settings: Mapping[str, Any], idempotency_key: str) -> dict[str, Any]:
        if not isinstance(idempotency_key, str):
            raise ValidationError("An explicit idempotency key is required.")
        return self._http.request("POST", self._project(project_id) + "/stores", data=settings, idempotency_key=idempotency_key)

    def update_store(self, project_id: str | UUID, store_id: str | UUID, settings: Mapping[str, Any], *, if_match: str | None = None) -> dict[str, Any]:
        return self._http.request("PATCH", self._store(project_id, store_id), data=settings, if_match=if_match)

    def get_overview(self, project_id: str | UUID, filters: Mapping[str, Any]) -> dict[str, Any]:
        return self._http.request("GET", self._project(project_id) + "/reports/overview", filters)

    def list_project_payments(self, project_id: str | UUID, filters: Mapping[str, Any] | None = None) -> dict[str, Any]:
        return self._http.request("GET", self._project(project_id) + "/payments", filters)

    def cancel_invoice(self, project_id: str | UUID, invoice_id: str | UUID, idempotency_key: str) -> dict[str, Any]:
        if not isinstance(idempotency_key, str):
            raise ValidationError("An explicit idempotency key is required.")
        return self._http.request("POST", self._project(project_id) + "/invoices/" + uuid_path(invoice_id) + "/cancel", data={}, idempotency_key=idempotency_key)

    def list_deliveries(self, project_id: str | UUID, store_id: str | UUID, filters: Mapping[str, Any] | None = None) -> dict[str, Any]:
        return self._http.request("GET", self._store(project_id, store_id) + "/deliveries", filters)

    def resend_delivery(self, project_id: str | UUID, store_id: str | UUID, delivery_id: str | UUID, idempotency_key: str) -> dict[str, Any]:
        if not isinstance(idempotency_key, str):
            raise ValidationError("An explicit idempotency key is required.")
        return self._http.request("POST", self._store(project_id, store_id) + "/deliveries/" + uuid_path(delivery_id) + "/resend", data={}, idempotency_key=idempotency_key)

    def list_invoices(
        self, project_id: str | UUID, filters: Mapping[str, Any] | None = None
    ) -> dict[str, Any]:
        return self._http.request("GET", self._project(project_id) + "/invoices", filters)

    def iter_invoices(
        self, project_id: str | UUID, filters: Mapping[str, Any] | None = None
    ) -> Iterator[dict[str, Any]]:
        if filters is not None and not isinstance(filters, Mapping):
            raise ValidationError("filters must be a mapping.")
        query = dict(filters or {})
        offset, limit = query.get("offset", 0), query.get("limit", 50)
        if (
            type(offset) is not int
            or not 0 <= offset <= 1_000_000
            or type(limit) is not int
            or not 1 <= limit <= 100
        ):
            raise ValidationError("Invalid invoice pagination limit or offset.")
        while True:
            page = self.list_invoices(project_id, {**query, "offset": offset, "limit": limit})
            rows, pagination = page.get("data"), page.get("pagination")
            if (
                not isinstance(rows, list)
                or not isinstance(pagination, dict)
                or type(pagination.get("offset")) is not int
                or pagination["offset"] != offset
                or type(pagination.get("limit")) is not int
                or pagination["limit"] != limit
                or type(pagination.get("has_more")) is not bool
            ):
                raise InvalidResponseError("Invoice response has invalid pagination metadata.")
            for row in rows:
                if not isinstance(row, dict):
                    raise InvalidResponseError("Invoice list contains an invalid item.")
                yield row
            if not pagination["has_more"]:
                return
            if not rows or offset + limit > 1_000_000:
                raise InvalidResponseError("Invoice pagination cannot advance safely.")
            offset += limit

    def list_project_payment_assets(self, project_id: str | UUID) -> dict[str, Any]:
        return self._http.request("GET", self._project(project_id) + "/payment-assets")

    def update_project_payment_asset(
        self, project_id: str | UUID, asset_id: str | UUID, policy: Mapping[str, Any]
    ) -> dict[str, Any]:
        return self._http.request(
            "PUT", self._project(project_id) + "/payment-assets/" + uuid_path(asset_id), data=policy
        )

    def list_token_candidates(
        self, project_id: str | UUID, chain_slug: str, filters: Mapping[str, Any] | None = None
    ) -> dict[str, Any]:
        if filters is not None and not isinstance(filters, Mapping):
            raise ValidationError("filters must be a mapping.")
        return self._http.request(
            "GET",
            self._project(project_id) + "/payment-token-candidates",
            {**(filters or {}), "chain_slug": chain_slug},
        )

    def register_token_asset(self, project_id: str | UUID, token: Mapping[str, Any]) -> dict[str, Any]:
        return self._http.request("POST", self._project(project_id) + "/payment-token-assets", data=token)

    def discover_custom_dex_pools(
        self, project_id: str | UUID, chain_slug: str, contract_address: str
    ) -> dict[str, Any]:
        return self._http.request(
            "GET",
            self._project(project_id) + "/payment-token-dex-pools",
            {"chain_slug": chain_slug, "contract_address": contract_address},
        )

    def register_custom_token(self, project_id: str | UUID, token: Mapping[str, Any]) -> dict[str, Any]:
        if not isinstance(token, Mapping):
            raise ValidationError("token must be a mapping.")
        payload = dict(token)
        if payload.get("price_usd") is not None:
            payload["price_usd"] = decimal_string(payload["price_usd"], "price_usd")
        return self._http.request(
            "POST", self._project(project_id) + "/payment-token-assets/custom", data=payload
        )

    def list_store_payment_assets(self, project_id: str | UUID, store_id: str | UUID) -> dict[str, Any]:
        return self._http.request("GET", self._store(project_id, store_id) + "/payment-assets")

    def update_store_payment_assets(
        self, project_id: str | UUID, store_id: str | UUID, assets: list[Mapping[str, Any]],
        *, if_match: str | None = None,
    ) -> dict[str, Any]:
        """REPLACE the entire on-chain selection. [] clears it; does not configure Lightning."""
        if not isinstance(assets, list):
            raise ValidationError("assets must be a list of asset_id/display_order objects.")
        return self._http.request(
            "PUT", self._store(project_id, store_id) + "/payment-assets", data={"assets": assets}, if_match=if_match
        )

    def update_store_confirmation_policy(
        self, project_id: str | UUID, store_id: str | UUID, asset_id: str | UUID, policy: Mapping[str, Any],
        *, if_match: str | None = None,
    ) -> dict[str, Any]:
        return self._http.request(
            "PUT",
            self._store(project_id, store_id)
            + "/payment-assets/"
            + uuid_path(asset_id)
            + "/confirmation-policy",
            data=policy,
            if_match=if_match,
        )

    def list_project_wallets(self, project_id: str | UUID) -> dict[str, Any]:
        """Public addresses and balances only. No private keys, recovery words or spending."""
        return self._http.request("GET", self._project(project_id) + "/wallets")

    def list_reconciliation(
        self, project_id: str | UUID, filters: Mapping[str, Any] | None = None
    ) -> dict[str, Any]:
        return self._http.request("GET", self._project(project_id) + "/reconciliation", filters)

    def get_reconciliation(
        self, project_id: str | UUID, public_invoice_id: str | UUID, page: int = 1
    ) -> dict[str, Any]:
        return self._http.request(
            "GET",
            self._project(project_id) + "/reconciliation/" + uuid_path(public_invoice_id),
            {"page": page},
        )

    @staticmethod
    def _project(project_id: str | UUID) -> str:
        return "/v1/projects/" + uuid_path(project_id)

    @classmethod
    def _store(cls, project_id: str | UUID, store_id: str | UUID) -> str:
        return cls._project(project_id) + "/stores/" + uuid_path(store_id)
