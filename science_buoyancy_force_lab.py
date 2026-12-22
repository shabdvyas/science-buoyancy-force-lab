"""Buoyancy force lab: Archimedes' principle for floating and sinking bodies."""

from dataclasses import dataclass

G = 9.81  # m/s^2


@dataclass
class Fluid:
    name: str
    density: float  # kg/m^3

    def pressure_at_depth(self, depth_m: float) -> float:
        """Gauge pressure (Pa) at a depth below the surface."""
        if depth_m < 0:
            raise ValueError("depth cannot be negative")
        return self.density * G * depth_m


@dataclass
class Body:
    name: str
    mass_kg: float
    volume_m3: float
    height_m: float = 1.0  # vertical extent, for draft estimates

    @property
    def density(self) -> float:
        return self.mass_kg / self.volume_m3

    @property
    def weight(self) -> float:
        return self.mass_kg * G


def buoyant_force(fluid: Fluid, submerged_volume_m3: float) -> float:
    """Archimedes: F_b = rho_fluid * V_submerged * g."""
    if submerged_volume_m3 < 0:
        raise ValueError("submerged volume cannot be negative")
    return fluid.density * submerged_volume_m3 * G


def submerged_fraction(body: Body, fluid: Fluid) -> float:
    """Fraction of volume below the surface at floating equilibrium.

    Returns 1.0 when the body is denser than the fluid (it sinks).
    """
    return min(1.0, body.density / fluid.density)


def floats(body: Body, fluid: Fluid) -> bool:
    return body.density < fluid.density


def draft_m(body: Body, fluid: Fluid) -> float:
    """How deep the body sits, assuming a uniform cross-section."""
    return body.height_m * submerged_fraction(body, fluid)


def apparent_weight(body: Body, fluid: Fluid, submerged_fraction_value: float = 1.0) -> float:
    """Weight reading on a scale while partly/fully immersed (N)."""
    if not 0.0 <= submerged_fraction_value <= 1.0:
        raise ValueError("fraction must be between 0 and 1")
    displaced = body.volume_m3 * submerged_fraction_value
    return body.weight - buoyant_force(fluid, displaced)


def extra_load_capacity(body: Body, fluid: Fluid) -> float:
    """Extra mass (kg) that can be added before the body is awash."""
    spare_volume = body.volume_m3 * (1.0 - submerged_fraction(body, fluid))
    return fluid.density * spare_volume


def net_force_fully_submerged(body: Body, fluid: Fluid) -> float:
    """Positive = rises, negative = sinks, when held fully underwater."""
    return buoyant_force(fluid, body.volume_m3) - body.weight


def terminal_direction(body: Body, fluid: Fluid) -> str:
    net = net_force_fully_submerged(body, fluid)
    if abs(net) < 1e-9:
        return "neutrally buoyant"
    return "rises" if net > 0 else "sinks"


def analyse(body: Body, fluid: Fluid) -> dict:
    return {
        "body": body.name,
        "fluid": fluid.name,
        "density_kg_m3": round(body.density, 1),
        "floats": floats(body, fluid),
        "submerged_percent": round(100 * submerged_fraction(body, fluid), 1),
        "draft_m": round(draft_m(body, fluid), 3),
        "buoyant_force_full_n": round(buoyant_force(fluid, body.volume_m3), 2),
        "apparent_weight_full_n": round(apparent_weight(body, fluid), 2),
        "extra_load_kg": round(extra_load_capacity(body, fluid), 2),
        "direction_if_submerged": terminal_direction(body, fluid),
    }


def main() -> None:
    water = Fluid("fresh water", 1000.0)
    seawater = Fluid("seawater", 1025.0)
    oil = Fluid("olive oil", 910.0)
    bodies = [
        Body("pine block", mass_kg=0.45, volume_m3=0.001, height_m=0.10),
        Body("ice cube", mass_kg=0.0917, volume_m3=0.0001, height_m=0.046),
        Body("steel bolt", mass_kg=0.078, volume_m3=0.00001, height_m=0.03),
        Body("toy boat hull", mass_kg=2.0, volume_m3=0.008, height_m=0.25),
        Body("helium balloon skin+gas", mass_kg=0.012, volume_m3=0.014, height_m=0.30),
    ]
    print("=== Buoyancy Force Lab ===")
    for body in bodies:
        for fluid in (water, seawater):
            info = analyse(body, fluid)
            state = "FLOATS" if info["floats"] else "SINKS"
            print(
                f"{info['body']:26s} in {info['fluid']:11s} {state:6s} "
                f"rho={info['density_kg_m3']:7.1f} kg/m3  "
                f"submerged={info['submerged_percent']:5.1f}%  "
                f"draft={info['draft_m']:.3f} m  "
                f"extra load={info['extra_load_kg']:.2f} kg"
            )
    print()
    print(f"Ice in oil: submerged {100 * submerged_fraction(bodies[1], oil):.1f}% "
          f"({terminal_direction(bodies[1], oil)} if pushed under)")
    print(f"Gauge pressure 5 m under seawater: {seawater.pressure_at_depth(5):,.0f} Pa")
    print(f"Steel bolt apparent weight in water: {apparent_weight(bodies[2], water):.3f} N "
          f"(in air {bodies[2].weight:.3f} N)")


if __name__ == "__main__":
    main()
