"""Helpers for the tests: recorded Vigicrues responses, served by a local server."""

from collections.abc import Awaitable, Mapping
from pathlib import Path
from typing import NamedTuple, Protocol

from vigicrues_client import VigicruesClient

RESPONSES_PATH = Path(__file__).parent / "responses"

# Content type of most recorded responses: see responses/README.md
JSON_UTF8 = "application/json;charset=UTF-8"


def recorded(file: str) -> bytes:
    """Return the body of a recorded response."""
    return (RESPONSES_PATH / file).read_bytes()


class Response(NamedTuple):
    """Response of the local server."""

    status: int
    content_type: str
    body: bytes


class Redirect(NamedTuple):
    """Redirection (HTTP 302) of the local server."""

    location: str


MAINTENANCE_PAGE = Response(200, "text/html", recorded("maintenance.html"))
"""Home page of the degraded site, served during maintenance."""

MAINTENANCE_REDIRECT = Redirect("/")
"""Sent during maintenance to the requests to the service."""


class Served(NamedTuple):
    """A client to a local server, started by `Serve`."""

    client: VigicruesClient
    requests: list[str]
    """Path and query string of each request received by the server."""


class Serve(Protocol):
    """Start a local server answering with the given response.

    `routes` maps request paths (e.g. `"/services/station.json"`), or paths with
    their query string (preferred when both match), to other responses or to
    redirections.
    """

    def __call__(
        self,
        status: int,
        content_type: str,
        body: bytes,
        routes: Mapping[str, Response | Redirect] | None = None,
    ) -> Awaitable[Served]: ...
