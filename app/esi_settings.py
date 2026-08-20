from __future__ import annotations

# The Client ID identifies the public desktop application registered by the
# PEARL developer. It is intentionally bundled with the executable. Desktop
# users authenticate through Authorization Code + PKCE and never provide or
# store a Client Secret.
DEFAULT_ESI_CLIENT_ID = "e69be319cc0948c59f00ec07c299585e"
DEFAULT_REDIRECT_URI = "http://localhost:8123/callback/"

BASE_ESI_SCOPES = (
    "esi-location.read_location.v1",
    "esi-ui.write_waypoint.v1",
)
MAIL_ESI_SCOPES = (
    "esi-mail.read_mail.v1",
    "esi-mail.send_mail.v1",
)
OPTIONAL_STRUCTURE_SEARCH_SCOPE = "esi-search.search_structures.v1"
OPTIONAL_STRUCTURE_INFO_SCOPE = "esi-universe.read_structures.v1"
OPTIONAL_STRUCTURE_ESI_SCOPES = (
    OPTIONAL_STRUCTURE_SEARCH_SCOPE,
    OPTIONAL_STRUCTURE_INFO_SCOPE,
)
FLEET_ESI_SCOPES = (
    "esi-fleets.read_fleet.v1",
)
ASSET_ESI_SCOPE = "esi-assets.read_assets.v1"
ASSET_ESI_SCOPES = (ASSET_ESI_SCOPE,)
SKILL_ESI_SCOPE = "esi-skills.read_skills.v1"
SKILL_ESI_SCOPES = (SKILL_ESI_SCOPE,)
BLUEPRINT_ESI_SCOPE = "esi-characters.read_blueprints.v1"
BLUEPRINT_ESI_SCOPES = (BLUEPRINT_ESI_SCOPE,)
INDUSTRY_JOBS_ESI_SCOPE = "esi-industry.read_character_jobs.v1"
INDUSTRY_JOBS_ESI_SCOPES = (INDUSTRY_JOBS_ESI_SCOPE,)
CONTACT_ESI_SCOPES = (
    "esi-characters.read_contacts.v1",
    "esi-corporations.read_contacts.v1",
    "esi-alliances.read_contacts.v1",
)
ESI_SCOPES = (
    BASE_ESI_SCOPES
    + MAIL_ESI_SCOPES
    + CONTACT_ESI_SCOPES
    + FLEET_ESI_SCOPES
    + ASSET_ESI_SCOPES
    + SKILL_ESI_SCOPES
    + BLUEPRINT_ESI_SCOPES
    + INDUSTRY_JOBS_ESI_SCOPES
    + OPTIONAL_STRUCTURE_ESI_SCOPES
)
