from ..enums import VehicleType


class Vehicle:
    def __init__(self, vehicle_type: VehicleType, vehicle_number: str):
        self.vehicle_type = vehicle_type
        self.vehicle_number = vehicle_number


class Car(Vehicle):
    def __init__(self, vehicle_number: str):
        super().__init__(VehicleType.CAR, vehicle_number)


class Bike(Vehicle):
    def __init__(self, vehicle_number: str):
        super().__init__(VehicleType.BIKE, vehicle_number)


class Bus(Vehicle):
    def __init__(self, vehicle_number: str):
        super().__init__(VehicleType.BUS, vehicle_number)
