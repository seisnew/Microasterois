from dataclasses import dataclass
import math


@dataclass
class EstadoCuerpo:
    x: float
    y: float
    vx: float
    vy: float
    ax: float = 0.0
    ay: float = 0.0
    radio: float = 16.0


def envolver_posicion(x: float, y: float, ancho: float, alto: float) -> tuple[float, float]:
    return x % ancho, y % alto


def limitar_velocidad(vx: float, vy: float, max_velocidad: float | None) -> tuple[float, float]:
    if max_velocidad is None or max_velocidad <= 0:
        return vx, vy
    rapidez = math.hypot(vx, vy)
    if rapidez > max_velocidad and rapidez > 0:
        factor = max_velocidad / rapidez
        return vx * factor, vy * factor
    return vx, vy


def paso_euler_implicito(
    estado: EstadoCuerpo,
    dt: float,
    ax_nueva: float | None = None,
    ay_nueva: float | None = None,
    max_velocidad: float | None = None,
    amortiguacion: float = 0.0,
    envolver: bool = True,
    ancho_mundo: float = 800.0,
    alto_mundo: float = 600.0,
) -> EstadoCuerpo:
    """
    Euler implicito:
      v_{t+dt} = v_t + a_{t+dt} * dt
      x_{t+dt} = x_t + v_{t+dt} * dt
    """
    if dt <= 0:
        return estado

    ax = estado.ax if ax_nueva is None else ax_nueva
    ay = estado.ay if ay_nueva is None else ay_nueva

    vx_sig = estado.vx + ax * dt
    vy_sig = estado.vy + ay * dt

    if amortiguacion > 0.0:
        arrastre = 1.0 / (1.0 + amortiguacion * dt)
        vx_sig *= arrastre
        vy_sig *= arrastre

    vx_sig, vy_sig = limitar_velocidad(vx_sig, vy_sig, max_velocidad)

    x_sig = estado.x + vx_sig * dt
    y_sig = estado.y + vy_sig * dt

    if envolver:
        x_sig, y_sig = envolver_posicion(x_sig, y_sig, ancho_mundo, alto_mundo)

    return EstadoCuerpo(
        x=x_sig,
        y=y_sig,
        vx=vx_sig,
        vy=vy_sig,
        ax=ax,
        ay=ay,
        radio=estado.radio,
    )
