"""Attacker-defender environment (proposal Sections 4.1, 4.3, 4.4)."""
from gymnasium.envs.registration import register

from .env import ENV_VERSION, VatAttackEnv

register(id="VatAttack-v0", entry_point="environment.env:VatAttackEnv")

__all__ = ["VatAttackEnv", "ENV_VERSION"]
