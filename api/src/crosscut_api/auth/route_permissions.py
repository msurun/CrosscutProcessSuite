"""Route permission mapping for the Crosscut API.

Defines permission requirements for each API route, separating public routes from
those that require authentication or specific permissions.
"""

from __future__ import annotations

from dataclasses import dataclass

# Sentinel indicating a valid session is sufficient; no specific permission needed.
AUTHENTICATED = "authenticated"


@dataclass(frozen=True)
class AnyOf:
    """A wrapper for alternative permission strings where any one suffices.

    Attributes:
        permissions: A tuple of permission identifiers; at least one must be
            present for the request to be authorized.
    """

    permissions: tuple[str, ...]


# A type representing either a single permission string or an AnyOf wrapper.
Requirement = str | AnyOf

# Public routes that bypass permission checks entirely.
PUBLIC_ROUTES: frozenset[tuple[str, str]] = frozenset(
    {("POST", "/auth/login"), ("GET", "/auth/config"), ("GET", "/health")}
)

# Mapping from (HTTP method, path) to the required permission.
ROUTE_PERMISSIONS: dict[tuple[str, str], Requirement] = {
    ("GET", "/live/loops"): "data.view",
    ("GET", "/live/loops/{loop_id}"): "data.view",
    # data.view (GET unless stated)
    ("GET", "/datasets"): "data.view",
    ("GET", "/datasets/{dataset_id}/tags"): "data.view",
    ("GET", "/datasets/{dataset_id}/series"): "data.view",
    ("GET", "/datasets/{dataset_id}/loops"): "data.view",
    ("GET", "/datasets/{dataset_id}/loops/{loop_name}/tuning"): "data.view",
    ("GET", "/datasets/{dataset_id}/loops/{loop_name}/benefit"): "data.view",
    ("GET", "/datasets/{dataset_id}/loops/{loop_name}/knowledge"): "data.view",
    ("GET", "/datasets/{dataset_id}/readiness"): "data.view",
    ("GET", "/fuzzy"): "data.view",
    ("GET", "/fuzzy/{system_id}"): "data.view",
    ("GET", "/fuzzy/{system_id}/versions"): "data.view",
    ("GET", "/fuzzy/{system_id}/versions/{version_id}"): "data.view",
    ("GET", "/supervisors"): "data.view",
    ("GET", "/supervisors/{sid}"): "data.view",
    ("GET", "/supervisors/{sid}/log"): "data.view",
    ("GET", "/anomaly"): "data.view",
    ("GET", "/equipment/models"): "data.view",
    ("GET", "/equipment/anomalies"): "data.view",
    ("POST", "/equipment/{equipment_id}/shelve"): "ctl.operate",
    ("DELETE", "/equipment/{equipment_id}/shelve"): "ctl.operate",
    ("PUT", "/equipment/events/{opened_utc}/{equipment_id}/outcome"): "ctl.operate",
    ("PUT", "/live/loops/{loop_id}/findings/{code}/outcome"): "ctl.operate",
    ("GET", "/live/finding-outcomes"): "data.view",
    ("GET", "/live/finding-outcomes/usefulness"): "data.view",
    ("GET", "/anomaly/{aid}"): "data.view",
    ("GET", "/anomaly/{aid}/model"): "data.view",
    ("GET", "/softsensor"): "data.view",
    ("GET", "/softsensor-presets"): "data.view",
    ("GET", "/softsensor/{sid}"): "data.view",
    ("GET", "/softsensor/{sid}/lab"): "data.view",
    ("GET", "/softsensor/{sid}/model"): "data.view",
    ("GET", "/softsensor/{sid}/runtime"): "data.view",
    ("GET", "/site"): "data.view",
    ("GET", "/site/import-settings"): "data.view",
    ("GET", "/site/status"): "data.view",
    ("GET", "/site/versions"): "data.view",
    ("GET", "/site/versions/{number}"): "data.view",
    ("GET", "/site/diff"): "data.view",
    ("GET", "/site/publish/pending"): "data.view",
    ("GET", "/site/tags.csv"): "data.view",
    ("GET", "/dependencies"): "data.view",
    ("GET", "/catalogue/mapping"): "data.view",
    # Loop templates (4.1): the library is readable, a site copy is a catalogue edit.
    ("GET", "/loop-templates"): "data.view",
    ("GET", "/loop-templates/{key}"): "data.view",
    # Saved trend charts (#204): each user keeps their own; sharing is checked in the handler.
    ("GET", "/trends/charts"): "data.view",
    ("POST", "/trends/charts"): "data.view",
    ("GET", "/trends/charts/{chart_id}"): "data.view",
    ("PUT", "/trends/charts/{chart_id}"): "data.view",
    ("DELETE", "/trends/charts/{chart_id}"): "data.view",
    ("POST", "/trends/charts/{chart_id}/copy"): "data.view",
    ("GET", "/sources"): "data.view",
    # Read-only history window of a catalogue source, cached as a dataset (#201).
    ("GET", "/sources/{source_id}/history"): "data.view",
    ("GET", "/schemas"): "data.view",
    ("GET", "/schemas/{name}"): "data.view",
    ("GET", "/config/{kind}/{config_id}"): "data.view",
    ("GET", "/runtime/status"): "data.view",
    ("GET", "/runtime/log"): "data.view",
    ("GET", "/runtime/variables"): "data.view",
    ("GET", "/runtime/jobs"): "data.view",
    # Observability (#170): health is read-only like the runtime page; the log export is admin.
    ("GET", "/admin/health"): "data.view",
    ("GET", "/admin/logs/export"): "users.manage",

    # APC core operator console (ADR 013): view for every role, operate for operator and up;
    # switch_off needs ctl.operate only, never a step-up
    ("GET", "/controllers"): "ctl.view",
    ("GET", "/controllers/{controller_id}"): "ctl.view",
    ("POST", "/controllers/{controller_id}/command"): "ctl.operate",
    ("PUT", "/controllers/{controller_id}/variables/{variable_id}"): "ctl.operate",

    # analysis.run (history proposals are read-only but still perform identification)
    ("GET", "/datasets/{dataset_id}/loops/{loop_name}/knowledge/proposal"): "analysis.run",
    ("GET", "/datasets/{dataset_id}/catalogue/proposals/modes"): "analysis.run",
    ("POST", "/fuzzy/diff"): "analysis.run",
    ("POST", "/fuzzy/infer"): "analysis.run",
    ("POST", "/fuzzy/matrix"): "analysis.run",
    ("POST", "/datasets/{dataset_id}/fuzzy/replay"): "analysis.run",
    ("POST", "/datasets/{dataset_id}/fuzzy/backtest"): "analysis.run",
    ("POST", "/datasets/{dataset_id}/supervisor/{sid}/advise"): "analysis.run",
    ("POST", "/supervisors/{sid}/log/{advice_id}/ack"): "analysis.run",
    ("GET", "/datasets/{dataset_id}/operating-envelope"): "analysis.run",
    ("POST", "/datasets/{dataset_id}/anomaly/{aid}/scan"): "analysis.run",
    ("POST", "/datasets/{dataset_id}/equipment/{equipment_id}/learn"): "analysis.run",
    ("POST", "/datasets/{dataset_id}/softsensor/{sid}/run"): "analysis.run",
    ("POST", "/datasets/{dataset_id}/softsensor/{sid}/alignment-scan"): "analysis.run",
    ("POST", "/datasets/{dataset_id}/softsensor/{sid}/validate"): "analysis.run",
    ("POST", "/intake/preview"): "analysis.run",
    ("POST", "/intake/check"): "analysis.run",
    ("POST", "/catalogue/suggest"): "analysis.run",
    ("POST", "/valve-test/plan"): "analysis.run",
    ("POST", "/datasets/{dataset_id}/loops/{loop_name}/valve-test/analyse"): "analysis.run",
    ("POST", "/valve-test/analyse-csv"): "analysis.run",
    ("POST", "/datasets/{dataset_id}/steps"): "analysis.run",

    # config.edit (PUT/POST)
    ("PUT", "/fuzzy/{system_id}"): "config.edit",
    ("PUT", "/supervisors/{sid}"): "config.edit",
    ("POST", "/datasets/{dataset_id}/supervisor/{sid}/replay"): "config.edit",
    ("PUT", "/anomaly/{aid}"): "config.edit",
    ("POST", "/datasets/{dataset_id}/anomaly/{aid}/fit"): "config.edit",
    ("PUT", "/softsensor/{sid}"): "config.edit",
    ("PUT", "/softsensor/{sid}/mode"): "config.edit",
    ("POST", "/softsensor/{sid}/lab"): "config.edit",
    ("POST", "/datasets/{dataset_id}/softsensor/{sid}/fit"): "config.edit",
    ("PUT", "/site"): "config.edit",
    ("DELETE", "/site/draft"): "config.edit",
    ("POST", "/site/publish"): "config.edit",
    ("POST", "/site/publish/approve"): "config.edit",
    ("POST", "/site/publish/reject"): "config.edit",
    ("POST", "/dependencies/confirm"): "config.edit",
    ("POST", "/site/tags.csv"): "config.edit",
    ("PUT", "/catalogue/mapping"): "config.edit",
    ("PUT", "/loop-templates/{key}"): "config.edit",
    ("PUT", "/config/{kind}/{config_id}"): "config.edit",
    ("PUT", "/datasets/{dataset_id}/loops/{loop_name}/knowledge"): "config.edit",
    ("POST", "/datasets/{dataset_id}/loops/migrate-knowledge"): "config.edit",

    # data.import (POST/DELETE)
    ("POST", "/intake/dataset"): "data.import",
    ("POST", "/intake/plant/upload"): "data.import",
    ("DELETE", "/intake/plant/upload/{upload_id}"): "data.import",
    ("POST", "/intake/plant/preview"): "data.import",
    ("POST", "/intake/plant/import"): "data.import",

    # connector.use (POST/GET)
    ("POST", "/sources/{source_id}/test"): "connector.use",
    ("GET", "/sources/{source_id}/browse"): "connector.use",
    ("POST", "/sources/{source_id}/read-live"): "connector.use",
    # Source management (#208): entries in site.json, secrets in the OS secret store.
    ("POST", "/sources/test-draft"): "connector.use",
    ("PUT", "/sources/{source_id}"): "config.edit",
    ("DELETE", "/sources/{source_id}"): "config.edit",
    ("GET", "/sources/{source_id}/secret"): "config.edit",
    ("PUT", "/sources/{source_id}/secret"): "config.edit",
    ("DELETE", "/sources/{source_id}/secret"): "config.edit",
    # Catalogue from a source (#209): rule tester, browse preview, import into site.json.
    ("GET", "/catalogue/naming/presets"): "data.view",
    ("POST", "/catalogue/naming/test"): "data.view",
    ("POST", "/sources/{source_id}/catalogue-preview"): "connector.use",
    ("POST", "/sources/{source_id}/catalogue-import"): "config.edit",

    # job.manage (POST/PATCH/DELETE)
    ("POST", "/runtime/jobs"): "job.manage",
    ("PATCH", "/runtime/jobs/{job_id}"): "job.manage",
    ("DELETE", "/runtime/jobs/{job_id}"): "job.manage",
    ("POST", "/runtime/jobs/{job_id}/start"): "job.manage",

    # job.stop (POST)
    ("POST", "/runtime/jobs/{job_id}/stop"): "job.stop",

    # gateway (various)
    ("POST", "/gateway/output-tests"): "gw.output.start",
    ("POST", "/gateway/output-tests/{target}/cancel"): "gw.output.cancel",
    ("GET", "/gateway/status"): "gw.view",
    ("GET", "/gateway/pending"): "gw.view",
    ("GET", "/gateway/mv-availability"): "gw.view",
    ("GET", "/gateway/audit"): "audit.view",
    ("POST", "/gateway/pending/{key}/approve"): "gw.approve",
    ("POST", "/gateway/pending/{key}/reject"): "gw.reject",
    ("POST", "/gateway/kill"): "gw.kill",
    ("POST", "/gateway/kill/reset"): "gw.kill.reset",
    ("PUT", "/gateway/mode"): AnyOf(
        (
            "gw.mode.down",
            "gw.mode.up.advisory",
            "gw.mode.up.dry_run",
            "gw.mode.up.confirm",
            "gw.mode.up.supervised",
        )
    ),
    ("POST", "/gateway/targets/{tag}/re-enable"): AnyOf(
        ("gw.re_enable.hold_off", "gw.re_enable.stopped")
    ),
    ("GET", "/gateway/policy"): "gw.view",
    ("GET", "/gateway/policy/draft"): "policy.edit",
    ("PUT", "/gateway/policy/draft"): "policy.edit",
    ("POST", "/gateway/policy/pin"): "policy.pin",
    ("POST", "/gateway/policy/reload"): "policy.reload",

    # multi-MV step-test planner (MPC 7.1a): proposals only, through the gateway confirm path
    ("POST", "/mpc/simulate"): "gw.view",
    ("GET", "/mpc/models/{model_id}"): "gw.view",
    ("POST", "/mpc/models/{model_id}/versions"): "config.edit",
    ("POST", "/mpc/step-plans/preview"): "gw.propose",
    ("POST", "/mpc/step-plans"): "gw.propose",
    ("GET", "/mpc/step-plans"): "gw.view",
    ("GET", "/mpc/step-plans/{plan_id}"): "gw.view",
    ("POST", "/mpc/step-plans/{plan_id}/advance"): "gw.propose",
    ("POST", "/mpc/step-plans/{plan_id}/abort"): "gw.reject",
    # supervisor proposals (ADR 014 section 7, #51): proposing setpoint advice needs gw.propose
    ("POST", "/supervisors/{sid}/propose"): "gw.propose",

    # tuning proposals (ADR 014): propose and roll back need gw.propose, approve its own
    # permission (second person, engineer or lead), reject is open to the operator
    ("POST", "/loops/{loop_id}/tuning/proposals"): "gw.propose",
    ("GET", "/tuning/proposals"): "gw.view",
    ("GET", "/tuning/proposals/{proposal_id}"): "gw.view",
    ("POST", "/tuning/proposals/{proposal_id}/approve"): "gw.approve.tuning",
    ("POST", "/tuning/proposals/{proposal_id}/reject"): "gw.reject",
    ("POST", "/tuning/proposals/{proposal_id}/escape"): "gw.approve.tuning",
    ("POST", "/tuning/proposals/{proposal_id}/rollback"): "gw.propose",
    ("GET", "/tuning/intents"): "gw.view",
    ("POST", "/tuning/intents/{key}/resolve"): "gw.approve.tuning",

    # auth (authenticated)
    ("POST", "/auth/logout"): AUTHENTICATED,
    ("GET", "/auth/me"): AUTHENTICATED,
    ("POST", "/auth/password"): AUTHENTICATED,
    ("POST", "/auth/stepup"): AUTHENTICATED,

    # auth (users.manage)
    # Backup and restore of configuration without history (#167): administrators only.
    ("GET", "/admin/backup"): "users.manage",
    ("POST", "/admin/backup/inspect"): "users.manage",
    ("POST", "/admin/backup/restore"): "users.manage",
    ("GET", "/auth/users"): "users.manage",
    ("GET", "/auth/users/{username}"): "users.manage",
    ("POST", "/auth/users"): "users.manage",
    ("PATCH", "/auth/users/{username}"): "users.manage",
    ("DELETE", "/auth/users/{username}"): "users.manage",
    ("GET", "/auth/settings"): "users.manage",
    ("GET", "/auth/pending"): "users.manage",
    ("POST", "/auth/pending/{pending_id}/approve"): "users.manage",
    ("POST", "/auth/users/{username}/password-reset"): "users.manage",
}


def requirement_for(method: str, path: str) -> Requirement | None:
    """Return the permission requirement for the given HTTP method and path.

    The ``method`` argument is case-insensitive; it is normalised to upper case
    before lookup. If the (method, path) pair is not present in
    :data:`ROUTE_PERMISSIONS`, ``None`` is returned.

    Args:
        method: The HTTP method (e.g. ``"GET"`` or ``"POST"``).
        path: The exact route path as defined in FastAPI.

    Returns:
        The permission requirement associated with the route, or ``None`` if the
        route is public or otherwise not listed.
    """
    return ROUTE_PERMISSIONS.get((method.upper(), path))
