import math
from abc import ABC, abstractmethod
from datetime import datetime
from typing import Dict, Optional
from ..enums import VehicleType


class PricingStrategy(ABC):
    @abstractmethod
    def calculate_fees(
        self, vehicle_type: VehicleType, entry_time: datetime, exit_time: datetime
    ) -> float:
        pass


class TimeBasedStrategy(PricingStrategy):

    DEFAULT_HOURLY_RATES: Dict[VehicleType, float] = {
        VehicleType.BIKE: 10,
        VehicleType.CAR: 20,
        VehicleType.BUS: 50,
    }

    def __init__(self, hourly_rates: Optional[Dict[VehicleType, float]] = None):
        if hourly_rates is None:
            hourly_rates = self.DEFAULT_HOURLY_RATES
        self._hourly_rates = dict(hourly_rates)

    def calculate_fees(
        self, vehicle_type: VehicleType, entry_time: datetime, exit_time: datetime
    ) -> float:
        if exit_time < entry_time:
            raise ValueError("exit_time is before entry_time")
        if vehicle_type not in self._hourly_rates:
            raise ValueError(f"No hourly rate for {vehicle_type}")
        hours_parked = (exit_time - entry_time).total_seconds() / 3600
        billable_hours = max(1, math.ceil(hours_parked))
        return billable_hours * self._hourly_rates[vehicle_type]


class EventBasedStrategy(PricingStrategy):

    DEFAULT_FLAT_FEES: Dict[VehicleType, float] = {
        VehicleType.BIKE: 50,
        VehicleType.CAR: 100,
        VehicleType.BUS: 300,
    }

    def __init__(self, flat_fees: Optional[Dict[VehicleType, float]] = None):
        if flat_fees is None:
            flat_fees = self.DEFAULT_FLAT_FEES
        self._flat_fees = dict(flat_fees)

    def calculate_fees(
        self, vehicle_type: VehicleType, entry_time: datetime, exit_time: datetime
    ) -> float:
        if vehicle_type not in self._flat_fees:
            raise ValueError(f"No flat fee for {vehicle_type}")
        return self._flat_fees[vehicle_type]
