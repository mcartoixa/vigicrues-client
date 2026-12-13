import json

import pytest

from vigicrues_client import (
    RiverSectionStation,
    VigicruesApiError,
    VigicruesBadValueError,
    VigicruesClient,
    VigicruesResponseError,
)

from .support import JSON_UTF8, Response, Serve, recorded

STATION_PATH = "/services/station.json"
RIVER_SECTION_PATH = "/services/v1.1/TronEntVigiCru.json"
TERRITORY_29_QUERY = f"{RIVER_SECTION_PATH}?CdEntVigiCru=29&TypEntVigiCru=5"
TERRITORY_29 = Response(200, JSON_UTF8, recorded("TronEntVigiCru_territory_29.json"))


def _routes(station: str, river_sections: Response) -> dict[str, Response]:
    """Serve the recorded details of a station, and the given river sections."""
    return {
        STATION_PATH: Response(
            200, "application/json", recorded(f"station_{station}.json")
        ),
        RIVER_SECTION_PATH: river_sections,
    }


async def test_get_station_river_section_returns_section_of_station(
    serve: Serve,
) -> None:
    client, requests = await serve(
        404, "text/plain", b"", _routes("E540031001", TERRITORY_29)
    )

    section = await client.get_station_river_section("E540031001")

    assert requests == [
        f"{STATION_PATH}?CdStationHydro=E540031001",
        TERRITORY_29_QUERY,
    ]
    assert section is not None
    assert section.code == "AP16"
    assert section.name == "Canche"
    assert section.territory_code == "29"
    assert len(section.stations) == 7
    assert RiverSectionStation("E540031001", "Brimeux") in section.stations


async def test_get_station_river_section_ignores_type_of_stations(
    serve: Serve,
) -> None:
    # The service sends the first station of the listing with type 7, the others
    # with type 8 (river section)
    client, _ = await serve(404, "text/plain", b"", _routes("D015850001", TERRITORY_29))

    section = await client.get_station_river_section("D015850001")

    assert section is not None
    assert section.code == "AP1"
    assert section.name == "Sambre"
    assert section.stations[0] == RiverSectionStation("D015850001", "Monceau-St-Waast")


async def test_get_station_river_section_returns_none_for_station_in_no_section(
    serve: Serve,
) -> None:
    client, requests = await serve(
        404, "text/plain", b"", _routes("E550572001", TERRITORY_29)
    )

    section = await client.get_station_river_section("E550572001")

    assert section is None
    assert requests == [
        f"{STATION_PATH}?CdStationHydro=E550572001",
        TERRITORY_29_QUERY,
    ]


async def test_get_station_river_section_raises_bad_value_for_unknown_station(
    serve: Serve,
) -> None:
    client, requests = await serve(
        404,
        "text/plain",
        b"",
        routes={
            STATION_PATH: Response(500, "text/html", recorded("station_unknown.html")),
            "/services/v1.1/StaEntVigiCru.json": Response(
                200, JSON_UTF8, recorded("StaEntVigiCru_unknown.json")
            ),
        },
    )

    with pytest.raises(VigicruesBadValueError) as error_info:
        await client.get_station_river_section("X000000000")

    assert error_info.value.message == "Code de station inconnu."
    assert requests == [
        f"{STATION_PATH}?CdStationHydro=X000000000",
        "/services/v1.1/StaEntVigiCru.json?CdEntVigiCru=X000000000&TypEntVigiCru=7",
    ]


async def test_get_station_river_section_raises_response_error_for_rejected_territory(
    serve: Serve,
) -> None:
    # The service rejects the river sections of territory 999, which no station is
    # known to be in: the response is served for the territory of Brimeux
    client, _ = await serve(
        404,
        "text/plain",
        b"",
        _routes(
            "E540031001",
            Response(200, JSON_UTF8, recorded("TronEntVigiCru_territory_999.json")),
        ),
    )

    with pytest.raises(
        VigicruesResponseError,
        match="Territory '29' of station 'E540031001' rejected: Problème",
    ) as error_info:
        await client.get_station_river_section("E540031001")

    assert isinstance(error_info.value.__cause__, VigicruesBadValueError)


@pytest.mark.parametrize(
    ("river_sections", "error_type", "match"),
    [
        pytest.param(
            Response(200, JSON_UTF8, recorded("TronEntVigiCru_missing_type.json")),
            VigicruesApiError,
            "Problème d'exécution du process",
            id="API error",
        ),
        pytest.param(
            Response(500, "text/html", recorded("station_unknown.html")),
            VigicruesResponseError,
            "HTTP status 500",
            id="HTTP error",
        ),
        pytest.param(
            Response(
                200,
                JSON_UTF8,
                json.dumps(
                    {
                        "ListEntVigiCru": [
                            {
                                "CdEntVigiCru": "AP1",
                                "LbEntVigiCru": "Sambre",
                                "aNMoinsUn": [],
                            }
                        ]
                    }
                ).encode(),
            ),
            VigicruesResponseError,
            "object for aNPlusUn",
            id="invalid payload",
        ),
    ],
)
async def test_get_station_river_section_passes_errors_of_river_sections(
    serve: Serve,
    river_sections: Response,
    error_type: type[Exception],
    match: str,
) -> None:
    client, _ = await serve(
        404, "text/plain", b"", _routes("E540031001", river_sections)
    )

    with pytest.raises(error_type, match=match) as error_info:
        await client.get_station_river_section("E540031001")

    assert not isinstance(error_info.value, VigicruesBadValueError)


@pytest.mark.live
async def test_get_station_river_section_from_vigicrues() -> None:
    async with VigicruesClient() as client:
        section = await client.get_station_river_section("E540031001")

    assert section is not None
    assert section.code == "AP16"
    assert section.territory_code == "29"


@pytest.mark.live
async def test_get_station_river_section_of_station_in_no_section_from_vigicrues() -> (
    None
):
    async with VigicruesClient() as client:
        section = await client.get_station_river_section("E550572001")

    assert section is None
