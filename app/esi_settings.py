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
    + OPTIONAL_STRUCTURE_ESI_SCOPES
)
