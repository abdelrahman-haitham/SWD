"""
===================================================================
  SMART HOME AUTOMATION SYSTEM
  Demonstrating Three Software Design Patterns
===================================================================
  Patterns Used:
    1. Singleton    — ConfigurationManager
    2. Observer     — EventBus + Room Sensors
    3. Strategy     — LightingStrategy (Adaptive / Scene / Manual)
===================================================================
"""

from __future__ import annotations
import time
from abc import ABC, abstractmethod
from typing import Callable


# ─────────────────────────────────────────────────────────────────
# PATTERN 1 · SINGLETON — ConfigurationManager
# Only ONE configuration registry may exist across the entire app.
# ─────────────────────────────────────────────────────────────────

class ConfigurationManager:
    """
    Singleton: guarantees a single shared configuration instance.
    Subsequent calls to ConfigurationManager() return the SAME object.
    """
    _instance: ConfigurationManager | None = None

    def __new__(cls) -> "ConfigurationManager":
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._settings: dict = {}
            print("[Singleton] ConfigurationManager created (first and only instance).")
        return cls._instance

    def set(self, key: str, value) -> None:
        self._settings[key] = value

    def get(self, key: str, default=None):
        return self._settings.get(key, default)

    def all(self) -> dict:
        return dict(self._settings)


# ─────────────────────────────────────────────────────────────────
# PATTERN 2 · OBSERVER — EventBus + Room Sensors
# Sensors (subjects) broadcast events; handlers (observers) react
# without the sensor knowing who is listening.
# ─────────────────────────────────────────────────────────────────

class EventBus:
    """Central publish-subscribe bus (the Observable/Subject)."""

    def __init__(self) -> None:
        self._listeners: dict[str, list[Callable]] = {}

    def subscribe(self, event: str, handler: Callable) -> None:
        self._listeners.setdefault(event, []).append(handler)
        print(f"[Observer]  '{handler.__name__}' subscribed to '{event}'")

    def publish(self, event: str, data: dict) -> None:
        print(f"\n[Observer]  Event published → '{event}' | data={data}")
        for handler in self._listeners.get(event, []):
            handler(data)


class MotionSensor:
    """Concrete subject: detects motion and fires events."""

    def __init__(self, room: str, bus: EventBus) -> None:
        self.room = room
        self._bus = bus

    def detect_motion(self, detected: bool) -> None:
        self._bus.publish(
            "motion_detected",
            {"room": self.room, "detected": detected, "ts": time.strftime("%H:%M:%S")},
        )


class TemperatureSensor:
    """Concrete subject: reports temperature readings."""

    def __init__(self, room: str, bus: EventBus) -> None:
        self.room = room
        self._bus = bus

    def report(self, celsius: float) -> None:
        self._bus.publish(
            "temperature_changed",
            {"room": self.room, "celsius": celsius, "ts": time.strftime("%H:%M:%S")},
        )


# Observer handlers (plain functions are perfectly valid observers)

def log_motion(data: dict) -> None:
    status = "🟢 Motion detected" if data["detected"] else "⚪ Motion cleared"
    print(f"           [Logger]     {status} in '{data['room']}' at {data['ts']}")


def security_alert(data: dict) -> None:
    if data["detected"]:
        print(f"           [Security]   ⚠️  Alert triggered for room '{data['room']}'!")


def climate_controller(data: dict) -> None:
    temp = data["celsius"]
    action = "❄️  cooling ON" if temp > 26 else ("🔥 heating ON" if temp < 18 else "✅ HVAC stable")
    print(f"           [Climate]    {temp}°C in '{data['room']}' → {action}")


# ─────────────────────────────────────────────────────────────────
# PATTERN 3 · STRATEGY — LightingStrategy
# Swap lighting algorithms at runtime without changing the Room class.
# ─────────────────────────────────────────────────────────────────

class LightingStrategy(ABC):
    """Abstract strategy interface."""

    @abstractmethod
    def apply(self, room: str, context: dict) -> str:
        ...


class AdaptiveLighting(LightingStrategy):
    """Adjusts brightness based on ambient light & occupancy."""

    def apply(self, room: str, context: dict) -> str:
        occupied = context.get("occupied", False)
        ambient  = context.get("ambient_lux", 300)
        if not occupied:
            return f"{room}: lights OFF (unoccupied)"
        brightness = max(10, 100 - int(ambient / 10))
        return f"{room}: adaptive brightness {brightness}% (ambient {ambient} lux)"


class SceneLighting(LightingStrategy):
    """Applies a named scene preset."""

    SCENES = {
        "movie":  ("2700K", 20),
        "dinner": ("3000K", 60),
        "work":   ("5000K", 90),
        "sleep":  ("2200K", 5),
    }

    def apply(self, room: str, context: dict) -> str:
        scene = context.get("scene", "work")
        color, brightness = self.SCENES.get(scene, ("4000K", 70))
        return f"{room}: scene '{scene}' → {brightness}% @ {color}"


class ManualLighting(LightingStrategy):
    """Direct control — user sets exact brightness."""

    def apply(self, room: str, context: dict) -> str:
        level = context.get("level", 50)
        return f"{room}: manual override → {level}%"


class Room:
    """Context class that delegates lighting behaviour to a strategy."""

    def __init__(self, name: str, strategy: LightingStrategy) -> None:
        self.name     = name
        self._strategy = strategy

    def set_strategy(self, strategy: LightingStrategy) -> None:
        print(f"[Strategy]  '{self.name}' strategy → {strategy.__class__.__name__}")
        self._strategy = strategy

    def update_lighting(self, context: dict) -> None:
        result = self._strategy.apply(self.name, context)
        print(f"[Strategy]  {result}")


# ─────────────────────────────────────────────────────────────────
# DEMO — wire everything together
# ─────────────────────────────────────────────────────────────────

def main() -> None:
    print("=" * 65)
    print("  SMART HOME AUTOMATION — Design Patterns Demo")
    print("=" * 65)

    # ── Singleton ────────────────────────────────────────────────
    print("\n── [ SINGLETON ] ─────────────────────────────────────────")
    cfg1 = ConfigurationManager()
    cfg1.set("home_name", "Maple House")
    cfg1.set("timezone",  "Africa/Cairo")

    cfg2 = ConfigurationManager()          # same object as cfg1
    cfg2.set("max_temp", 28)

    print(f"[Singleton] cfg1 is cfg2 → {cfg1 is cfg2}")
    print(f"[Singleton] Shared config → {cfg1.all()}")

    # ── Observer ─────────────────────────────────────────────────
    print("\n── [ OBSERVER ] ──────────────────────────────────────────")
    bus = EventBus()

    bus.subscribe("motion_detected",   log_motion)
    bus.subscribe("motion_detected",   security_alert)
    bus.subscribe("temperature_changed", climate_controller)

    living_motion = MotionSensor("Living Room", bus)
    living_temp   = TemperatureSensor("Living Room", bus)
    bedroom_temp  = TemperatureSensor("Bedroom", bus)

    living_motion.detect_motion(True)
    living_motion.detect_motion(False)
    living_temp.report(29)           # hot → cooling
    bedroom_temp.report(16)          # cold → heating

    # ── Strategy ─────────────────────────────────────────────────
    print("\n── [ STRATEGY ] ──────────────────────────────────────────")
    living = Room("Living Room", AdaptiveLighting())
    living.update_lighting({"occupied": True, "ambient_lux": 120})

    living.set_strategy(SceneLighting())
    living.update_lighting({"scene": "movie"})

    living.set_strategy(ManualLighting())
    living.update_lighting({"level": 75})

    bedroom = Room("Bedroom", SceneLighting())
    bedroom.update_lighting({"scene": "sleep"})

    print("\n" + "=" * 65)
    print("  Demo complete.")
    print("=" * 65)


if __name__ == "__main__":
    main()
