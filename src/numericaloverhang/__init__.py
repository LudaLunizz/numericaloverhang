"""numericaloverhang: clean-room referee of the additive-manufacturing layer (overhang) filter."""
from .filter import Grid, forward, backward, unsupported, FREE, VOID, PASSIVE

__all__ = ["Grid", "forward", "backward", "unsupported", "FREE", "VOID", "PASSIVE"]
