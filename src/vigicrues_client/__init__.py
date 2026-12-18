"""Asynchronous Python client for Vigicrues, the French flood vigilance service.

.. include:: ../../README.md
   :start-after: <!-- docs:start -->
   :end-before: <!-- docs:end -->
"""

from ._client import VigicruesClient
from ._errors import (
    VigicruesApiError,
    VigicruesBadValueError,
    VigicruesConnectionError,
    VigicruesError,
    VigicruesNotFoundError,
    VigicruesRateLimitError,
    VigicruesResponseError,
    VigicruesUnknownValueError,
)
from ._models import (
    BasinStation,
    BulletinRiverSection,
    Forecast,
    ForecastPoint,
    HistoricalFlood,
    Observation,
    ObservationSeries,
    Quantity,
    RiverSection,
    RiverSectionStation,
    RiverSectionSummary,
    RiverSectionVigilance,
    Station,
    StationSummary,
    Territory,
    TerritoryBulletin,
    TerritoryRiverSection,
    TerritorySummary,
    VigilanceLevel,
    VigilanceLevels,
)

__all__ = [
    "BasinStation",
    "BulletinRiverSection",
    "Forecast",
    "ForecastPoint",
    "HistoricalFlood",
    "Observation",
    "ObservationSeries",
    "Quantity",
    "RiverSection",
    "RiverSectionStation",
    "RiverSectionSummary",
    "RiverSectionVigilance",
    "Station",
    "StationSummary",
    "Territory",
    "TerritoryBulletin",
    "TerritoryRiverSection",
    "TerritorySummary",
    "VigicruesApiError",
    "VigicruesBadValueError",
    "VigicruesClient",
    "VigicruesConnectionError",
    "VigicruesError",
    "VigicruesNotFoundError",
    "VigicruesRateLimitError",
    "VigicruesResponseError",
    "VigicruesUnknownValueError",
    "VigilanceLevel",
    "VigilanceLevels",
]
