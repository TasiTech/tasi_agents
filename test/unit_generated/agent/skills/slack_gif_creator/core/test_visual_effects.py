from __future__ import annotations

from test.unit_generated._helpers import (
    assert_behavior_negative,
    assert_behavior_positive,
    assert_function_count_snapshot,
    assert_function_snapshot,
    assert_module_importable,
    assert_source_compilable,
    assert_symbol_snapshot,
)

MODULE_PATH = "src.agent.skills.slack-gif-creator.core.visual_effects"
SOURCE_FILE = "src/agent/skills/slack-gif-creator/core/visual_effects.py"
EXPECTED_TOP_LEVEL_SYMBOLS = ['Particle', 'ParticleSystem', 'add_motion_blur', 'create_impact_flash', 'create_shockwave_rings', 'create_explosion_effect', 'add_glow_effect', 'add_drop_shadow', 'create_speed_lines', 'create_screen_shake_offset', 'apply_screen_shake']
EXPECTED_FUNCTION_SNAPSHOTS = [{'qualname': 'Particle.__init__', 'is_async': False, 'signature': "(self, x: float, y: float, vx: float, vy: float, lifetime: float, color: tuple[int, int, int], size: int = 3, shape: str = 'circle')", 'occurrence': 1}, {'qualname': 'Particle.update', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, {'qualname': 'Particle.is_alive', 'is_async': False, 'signature': '(self) -> bool', 'occurrence': 1}, {'qualname': 'Particle.get_alpha', 'is_async': False, 'signature': '(self) -> float', 'occurrence': 1}, {'qualname': 'Particle.render', 'is_async': False, 'signature': '(self, frame: Image.Image)', 'occurrence': 1}, {'qualname': 'ParticleSystem.__init__', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, {'qualname': 'ParticleSystem.emit', 'is_async': False, 'signature': "(self, x: int, y: int, count: int = 10, spread: float = 2.0, speed: float = 5.0, color: tuple[int, int, int] = (255, 200, 0), lifetime: float = 20.0, size: int = 3, shape: str = 'circle')", 'occurrence': 1}, {'qualname': 'ParticleSystem.emit_confetti', 'is_async': False, 'signature': '(self, x: int, y: int, count: int = 20, colors: Optional[list[tuple[int, int, int]]] = None)', 'occurrence': 1}, {'qualname': 'ParticleSystem.emit_sparkles', 'is_async': False, 'signature': '(self, x: int, y: int, count: int = 15)', 'occurrence': 1}, {'qualname': 'ParticleSystem.update', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, {'qualname': 'ParticleSystem.render', 'is_async': False, 'signature': '(self, frame: Image.Image)', 'occurrence': 1}, {'qualname': 'ParticleSystem.get_particle_count', 'is_async': False, 'signature': '(self) -> int', 'occurrence': 1}, {'qualname': 'add_motion_blur', 'is_async': False, 'signature': '(frame: Image.Image, prev_frame: Optional[Image.Image], blur_amount: float = 0.5) -> Image.Image', 'occurrence': 1}, {'qualname': 'create_impact_flash', 'is_async': False, 'signature': '(frame: Image.Image, position: tuple[int, int], radius: int = 100, intensity: float = 0.7) -> Image.Image', 'occurrence': 1}, {'qualname': 'create_shockwave_rings', 'is_async': False, 'signature': '(frame: Image.Image, position: tuple[int, int], radii: list[int], color: tuple[int, int, int] = (255, 200, 0), width: int = 3) -> Image.Image', 'occurrence': 1}, {'qualname': 'create_explosion_effect', 'is_async': False, 'signature': '(frame: Image.Image, position: tuple[int, int], radius: int, progress: float, color: tuple[int, int, int] = (255, 150, 0)) -> Image.Image', 'occurrence': 1}, {'qualname': 'add_glow_effect', 'is_async': False, 'signature': '(frame: Image.Image, mask_color: tuple[int, int, int], glow_color: tuple[int, int, int], blur_radius: int = 10) -> Image.Image', 'occurrence': 1}, {'qualname': 'add_drop_shadow', 'is_async': False, 'signature': '(frame: Image.Image, object_bounds: tuple[int, int, int, int], shadow_offset: tuple[int, int] = (5, 5), shadow_color: tuple[int, int, int] = (0, 0, 0), blur: int = 5) -> Image.Image', 'occurrence': 1}, {'qualname': 'create_speed_lines', 'is_async': False, 'signature': '(frame: Image.Image, position: tuple[int, int], direction: float, length: int = 50, count: int = 5, color: tuple[int, int, int] = (200, 200, 200)) -> Image.Image', 'occurrence': 1}, {'qualname': 'create_screen_shake_offset', 'is_async': False, 'signature': '(intensity: int, frame_index: int) -> tuple[int, int]', 'occurrence': 1}, {'qualname': 'apply_screen_shake', 'is_async': False, 'signature': '(frame: Image.Image, intensity: int, frame_index: int) -> Image.Image', 'occurrence': 1}]


def test_source_compilable() -> None:
    assert_source_compilable(SOURCE_FILE)


def test_top_level_symbols_snapshot() -> None:
    assert_symbol_snapshot(SOURCE_FILE, EXPECTED_TOP_LEVEL_SYMBOLS)


def test_function_count_snapshot() -> None:
    assert_function_count_snapshot(SOURCE_FILE, len(EXPECTED_FUNCTION_SNAPSHOTS))


def test_module_importable() -> None:
    assert_module_importable(MODULE_PATH)



def test_function_snapshot__0001_particle___init() -> None:
    assert_function_snapshot(SOURCE_FILE, 'Particle.__init__', {'qualname': 'Particle.__init__', 'is_async': False, 'signature': "(self, x: float, y: float, vx: float, vy: float, lifetime: float, color: tuple[int, int, int], size: int = 3, shape: str = 'circle')", 'occurrence': 1})


def test_behavior_positive_1__0001_particle___init() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'Particle.__init__', 'is_async': False, 'signature': "(self, x: float, y: float, vx: float, vy: float, lifetime: float, color: tuple[int, int, int], size: int = 3, shape: str = 'circle')", 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0001_particle___init() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'Particle.__init__', 'is_async': False, 'signature': "(self, x: float, y: float, vx: float, vy: float, lifetime: float, color: tuple[int, int, int], size: int = 3, shape: str = 'circle')", 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0001_particle___init() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'Particle.__init__', 'is_async': False, 'signature': "(self, x: float, y: float, vx: float, vy: float, lifetime: float, color: tuple[int, int, int], size: int = 3, shape: str = 'circle')", 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0001_particle___init() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'Particle.__init__', 'is_async': False, 'signature': "(self, x: float, y: float, vx: float, vy: float, lifetime: float, color: tuple[int, int, int], size: int = 3, shape: str = 'circle')", 'occurrence': 1}, variant=2)


def test_function_snapshot__0002_particle_update() -> None:
    assert_function_snapshot(SOURCE_FILE, 'Particle.update', {'qualname': 'Particle.update', 'is_async': False, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0002_particle_update() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'Particle.update', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0002_particle_update() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'Particle.update', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0002_particle_update() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'Particle.update', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0002_particle_update() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'Particle.update', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0003_particle_is_alive() -> None:
    assert_function_snapshot(SOURCE_FILE, 'Particle.is_alive', {'qualname': 'Particle.is_alive', 'is_async': False, 'signature': '(self) -> bool', 'occurrence': 1})


def test_behavior_positive_1__0003_particle_is_alive() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'Particle.is_alive', 'is_async': False, 'signature': '(self) -> bool', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0003_particle_is_alive() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'Particle.is_alive', 'is_async': False, 'signature': '(self) -> bool', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0003_particle_is_alive() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'Particle.is_alive', 'is_async': False, 'signature': '(self) -> bool', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0003_particle_is_alive() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'Particle.is_alive', 'is_async': False, 'signature': '(self) -> bool', 'occurrence': 1}, variant=2)


def test_function_snapshot__0004_particle_get_alpha() -> None:
    assert_function_snapshot(SOURCE_FILE, 'Particle.get_alpha', {'qualname': 'Particle.get_alpha', 'is_async': False, 'signature': '(self) -> float', 'occurrence': 1})


def test_behavior_positive_1__0004_particle_get_alpha() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'Particle.get_alpha', 'is_async': False, 'signature': '(self) -> float', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0004_particle_get_alpha() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'Particle.get_alpha', 'is_async': False, 'signature': '(self) -> float', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0004_particle_get_alpha() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'Particle.get_alpha', 'is_async': False, 'signature': '(self) -> float', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0004_particle_get_alpha() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'Particle.get_alpha', 'is_async': False, 'signature': '(self) -> float', 'occurrence': 1}, variant=2)


def test_function_snapshot__0005_particle_render() -> None:
    assert_function_snapshot(SOURCE_FILE, 'Particle.render', {'qualname': 'Particle.render', 'is_async': False, 'signature': '(self, frame: Image.Image)', 'occurrence': 1})


def test_behavior_positive_1__0005_particle_render() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'Particle.render', 'is_async': False, 'signature': '(self, frame: Image.Image)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0005_particle_render() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'Particle.render', 'is_async': False, 'signature': '(self, frame: Image.Image)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0005_particle_render() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'Particle.render', 'is_async': False, 'signature': '(self, frame: Image.Image)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0005_particle_render() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'Particle.render', 'is_async': False, 'signature': '(self, frame: Image.Image)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0006_particlesystem___init() -> None:
    assert_function_snapshot(SOURCE_FILE, 'ParticleSystem.__init__', {'qualname': 'ParticleSystem.__init__', 'is_async': False, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0006_particlesystem___init() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ParticleSystem.__init__', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0006_particlesystem___init() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ParticleSystem.__init__', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0006_particlesystem___init() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ParticleSystem.__init__', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0006_particlesystem___init() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ParticleSystem.__init__', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0007_particlesystem_emit() -> None:
    assert_function_snapshot(SOURCE_FILE, 'ParticleSystem.emit', {'qualname': 'ParticleSystem.emit', 'is_async': False, 'signature': "(self, x: int, y: int, count: int = 10, spread: float = 2.0, speed: float = 5.0, color: tuple[int, int, int] = (255, 200, 0), lifetime: float = 20.0, size: int = 3, shape: str = 'circle')", 'occurrence': 1})


def test_behavior_positive_1__0007_particlesystem_emit() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ParticleSystem.emit', 'is_async': False, 'signature': "(self, x: int, y: int, count: int = 10, spread: float = 2.0, speed: float = 5.0, color: tuple[int, int, int] = (255, 200, 0), lifetime: float = 20.0, size: int = 3, shape: str = 'circle')", 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0007_particlesystem_emit() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ParticleSystem.emit', 'is_async': False, 'signature': "(self, x: int, y: int, count: int = 10, spread: float = 2.0, speed: float = 5.0, color: tuple[int, int, int] = (255, 200, 0), lifetime: float = 20.0, size: int = 3, shape: str = 'circle')", 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0007_particlesystem_emit() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ParticleSystem.emit', 'is_async': False, 'signature': "(self, x: int, y: int, count: int = 10, spread: float = 2.0, speed: float = 5.0, color: tuple[int, int, int] = (255, 200, 0), lifetime: float = 20.0, size: int = 3, shape: str = 'circle')", 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0007_particlesystem_emit() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ParticleSystem.emit', 'is_async': False, 'signature': "(self, x: int, y: int, count: int = 10, spread: float = 2.0, speed: float = 5.0, color: tuple[int, int, int] = (255, 200, 0), lifetime: float = 20.0, size: int = 3, shape: str = 'circle')", 'occurrence': 1}, variant=2)


def test_function_snapshot__0008_particlesystem_emit_confetti() -> None:
    assert_function_snapshot(SOURCE_FILE, 'ParticleSystem.emit_confetti', {'qualname': 'ParticleSystem.emit_confetti', 'is_async': False, 'signature': '(self, x: int, y: int, count: int = 20, colors: Optional[list[tuple[int, int, int]]] = None)', 'occurrence': 1})


def test_behavior_positive_1__0008_particlesystem_emit_confetti() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ParticleSystem.emit_confetti', 'is_async': False, 'signature': '(self, x: int, y: int, count: int = 20, colors: Optional[list[tuple[int, int, int]]] = None)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0008_particlesystem_emit_confetti() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ParticleSystem.emit_confetti', 'is_async': False, 'signature': '(self, x: int, y: int, count: int = 20, colors: Optional[list[tuple[int, int, int]]] = None)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0008_particlesystem_emit_confetti() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ParticleSystem.emit_confetti', 'is_async': False, 'signature': '(self, x: int, y: int, count: int = 20, colors: Optional[list[tuple[int, int, int]]] = None)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0008_particlesystem_emit_confetti() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ParticleSystem.emit_confetti', 'is_async': False, 'signature': '(self, x: int, y: int, count: int = 20, colors: Optional[list[tuple[int, int, int]]] = None)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0009_particlesystem_emit_sparkles() -> None:
    assert_function_snapshot(SOURCE_FILE, 'ParticleSystem.emit_sparkles', {'qualname': 'ParticleSystem.emit_sparkles', 'is_async': False, 'signature': '(self, x: int, y: int, count: int = 15)', 'occurrence': 1})


def test_behavior_positive_1__0009_particlesystem_emit_sparkles() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ParticleSystem.emit_sparkles', 'is_async': False, 'signature': '(self, x: int, y: int, count: int = 15)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0009_particlesystem_emit_sparkles() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ParticleSystem.emit_sparkles', 'is_async': False, 'signature': '(self, x: int, y: int, count: int = 15)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0009_particlesystem_emit_sparkles() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ParticleSystem.emit_sparkles', 'is_async': False, 'signature': '(self, x: int, y: int, count: int = 15)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0009_particlesystem_emit_sparkles() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ParticleSystem.emit_sparkles', 'is_async': False, 'signature': '(self, x: int, y: int, count: int = 15)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0010_particlesystem_update() -> None:
    assert_function_snapshot(SOURCE_FILE, 'ParticleSystem.update', {'qualname': 'ParticleSystem.update', 'is_async': False, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0010_particlesystem_update() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ParticleSystem.update', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0010_particlesystem_update() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ParticleSystem.update', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0010_particlesystem_update() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ParticleSystem.update', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0010_particlesystem_update() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ParticleSystem.update', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0011_particlesystem_render() -> None:
    assert_function_snapshot(SOURCE_FILE, 'ParticleSystem.render', {'qualname': 'ParticleSystem.render', 'is_async': False, 'signature': '(self, frame: Image.Image)', 'occurrence': 1})


def test_behavior_positive_1__0011_particlesystem_render() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ParticleSystem.render', 'is_async': False, 'signature': '(self, frame: Image.Image)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0011_particlesystem_render() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ParticleSystem.render', 'is_async': False, 'signature': '(self, frame: Image.Image)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0011_particlesystem_render() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ParticleSystem.render', 'is_async': False, 'signature': '(self, frame: Image.Image)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0011_particlesystem_render() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ParticleSystem.render', 'is_async': False, 'signature': '(self, frame: Image.Image)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0012_particlesystem_get_particle_count() -> None:
    assert_function_snapshot(SOURCE_FILE, 'ParticleSystem.get_particle_count', {'qualname': 'ParticleSystem.get_particle_count', 'is_async': False, 'signature': '(self) -> int', 'occurrence': 1})


def test_behavior_positive_1__0012_particlesystem_get_particle_count() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ParticleSystem.get_particle_count', 'is_async': False, 'signature': '(self) -> int', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0012_particlesystem_get_particle_count() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ParticleSystem.get_particle_count', 'is_async': False, 'signature': '(self) -> int', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0012_particlesystem_get_particle_count() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ParticleSystem.get_particle_count', 'is_async': False, 'signature': '(self) -> int', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0012_particlesystem_get_particle_count() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ParticleSystem.get_particle_count', 'is_async': False, 'signature': '(self) -> int', 'occurrence': 1}, variant=2)


def test_function_snapshot__0013_add_motion_blur() -> None:
    assert_function_snapshot(SOURCE_FILE, 'add_motion_blur', {'qualname': 'add_motion_blur', 'is_async': False, 'signature': '(frame: Image.Image, prev_frame: Optional[Image.Image], blur_amount: float = 0.5) -> Image.Image', 'occurrence': 1})


def test_behavior_positive_1__0013_add_motion_blur() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'add_motion_blur', 'is_async': False, 'signature': '(frame: Image.Image, prev_frame: Optional[Image.Image], blur_amount: float = 0.5) -> Image.Image', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0013_add_motion_blur() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'add_motion_blur', 'is_async': False, 'signature': '(frame: Image.Image, prev_frame: Optional[Image.Image], blur_amount: float = 0.5) -> Image.Image', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0013_add_motion_blur() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'add_motion_blur', 'is_async': False, 'signature': '(frame: Image.Image, prev_frame: Optional[Image.Image], blur_amount: float = 0.5) -> Image.Image', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0013_add_motion_blur() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'add_motion_blur', 'is_async': False, 'signature': '(frame: Image.Image, prev_frame: Optional[Image.Image], blur_amount: float = 0.5) -> Image.Image', 'occurrence': 1}, variant=2)


def test_function_snapshot__0014_create_impact_flash() -> None:
    assert_function_snapshot(SOURCE_FILE, 'create_impact_flash', {'qualname': 'create_impact_flash', 'is_async': False, 'signature': '(frame: Image.Image, position: tuple[int, int], radius: int = 100, intensity: float = 0.7) -> Image.Image', 'occurrence': 1})


def test_behavior_positive_1__0014_create_impact_flash() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'create_impact_flash', 'is_async': False, 'signature': '(frame: Image.Image, position: tuple[int, int], radius: int = 100, intensity: float = 0.7) -> Image.Image', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0014_create_impact_flash() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'create_impact_flash', 'is_async': False, 'signature': '(frame: Image.Image, position: tuple[int, int], radius: int = 100, intensity: float = 0.7) -> Image.Image', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0014_create_impact_flash() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'create_impact_flash', 'is_async': False, 'signature': '(frame: Image.Image, position: tuple[int, int], radius: int = 100, intensity: float = 0.7) -> Image.Image', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0014_create_impact_flash() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'create_impact_flash', 'is_async': False, 'signature': '(frame: Image.Image, position: tuple[int, int], radius: int = 100, intensity: float = 0.7) -> Image.Image', 'occurrence': 1}, variant=2)


def test_function_snapshot__0015_create_shockwave_rings() -> None:
    assert_function_snapshot(SOURCE_FILE, 'create_shockwave_rings', {'qualname': 'create_shockwave_rings', 'is_async': False, 'signature': '(frame: Image.Image, position: tuple[int, int], radii: list[int], color: tuple[int, int, int] = (255, 200, 0), width: int = 3) -> Image.Image', 'occurrence': 1})


def test_behavior_positive_1__0015_create_shockwave_rings() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'create_shockwave_rings', 'is_async': False, 'signature': '(frame: Image.Image, position: tuple[int, int], radii: list[int], color: tuple[int, int, int] = (255, 200, 0), width: int = 3) -> Image.Image', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0015_create_shockwave_rings() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'create_shockwave_rings', 'is_async': False, 'signature': '(frame: Image.Image, position: tuple[int, int], radii: list[int], color: tuple[int, int, int] = (255, 200, 0), width: int = 3) -> Image.Image', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0015_create_shockwave_rings() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'create_shockwave_rings', 'is_async': False, 'signature': '(frame: Image.Image, position: tuple[int, int], radii: list[int], color: tuple[int, int, int] = (255, 200, 0), width: int = 3) -> Image.Image', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0015_create_shockwave_rings() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'create_shockwave_rings', 'is_async': False, 'signature': '(frame: Image.Image, position: tuple[int, int], radii: list[int], color: tuple[int, int, int] = (255, 200, 0), width: int = 3) -> Image.Image', 'occurrence': 1}, variant=2)


def test_function_snapshot__0016_create_explosion_effect() -> None:
    assert_function_snapshot(SOURCE_FILE, 'create_explosion_effect', {'qualname': 'create_explosion_effect', 'is_async': False, 'signature': '(frame: Image.Image, position: tuple[int, int], radius: int, progress: float, color: tuple[int, int, int] = (255, 150, 0)) -> Image.Image', 'occurrence': 1})


def test_behavior_positive_1__0016_create_explosion_effect() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'create_explosion_effect', 'is_async': False, 'signature': '(frame: Image.Image, position: tuple[int, int], radius: int, progress: float, color: tuple[int, int, int] = (255, 150, 0)) -> Image.Image', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0016_create_explosion_effect() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'create_explosion_effect', 'is_async': False, 'signature': '(frame: Image.Image, position: tuple[int, int], radius: int, progress: float, color: tuple[int, int, int] = (255, 150, 0)) -> Image.Image', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0016_create_explosion_effect() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'create_explosion_effect', 'is_async': False, 'signature': '(frame: Image.Image, position: tuple[int, int], radius: int, progress: float, color: tuple[int, int, int] = (255, 150, 0)) -> Image.Image', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0016_create_explosion_effect() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'create_explosion_effect', 'is_async': False, 'signature': '(frame: Image.Image, position: tuple[int, int], radius: int, progress: float, color: tuple[int, int, int] = (255, 150, 0)) -> Image.Image', 'occurrence': 1}, variant=2)


def test_function_snapshot__0017_add_glow_effect() -> None:
    assert_function_snapshot(SOURCE_FILE, 'add_glow_effect', {'qualname': 'add_glow_effect', 'is_async': False, 'signature': '(frame: Image.Image, mask_color: tuple[int, int, int], glow_color: tuple[int, int, int], blur_radius: int = 10) -> Image.Image', 'occurrence': 1})


def test_behavior_positive_1__0017_add_glow_effect() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'add_glow_effect', 'is_async': False, 'signature': '(frame: Image.Image, mask_color: tuple[int, int, int], glow_color: tuple[int, int, int], blur_radius: int = 10) -> Image.Image', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0017_add_glow_effect() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'add_glow_effect', 'is_async': False, 'signature': '(frame: Image.Image, mask_color: tuple[int, int, int], glow_color: tuple[int, int, int], blur_radius: int = 10) -> Image.Image', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0017_add_glow_effect() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'add_glow_effect', 'is_async': False, 'signature': '(frame: Image.Image, mask_color: tuple[int, int, int], glow_color: tuple[int, int, int], blur_radius: int = 10) -> Image.Image', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0017_add_glow_effect() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'add_glow_effect', 'is_async': False, 'signature': '(frame: Image.Image, mask_color: tuple[int, int, int], glow_color: tuple[int, int, int], blur_radius: int = 10) -> Image.Image', 'occurrence': 1}, variant=2)


def test_function_snapshot__0018_add_drop_shadow() -> None:
    assert_function_snapshot(SOURCE_FILE, 'add_drop_shadow', {'qualname': 'add_drop_shadow', 'is_async': False, 'signature': '(frame: Image.Image, object_bounds: tuple[int, int, int, int], shadow_offset: tuple[int, int] = (5, 5), shadow_color: tuple[int, int, int] = (0, 0, 0), blur: int = 5) -> Image.Image', 'occurrence': 1})


def test_behavior_positive_1__0018_add_drop_shadow() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'add_drop_shadow', 'is_async': False, 'signature': '(frame: Image.Image, object_bounds: tuple[int, int, int, int], shadow_offset: tuple[int, int] = (5, 5), shadow_color: tuple[int, int, int] = (0, 0, 0), blur: int = 5) -> Image.Image', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0018_add_drop_shadow() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'add_drop_shadow', 'is_async': False, 'signature': '(frame: Image.Image, object_bounds: tuple[int, int, int, int], shadow_offset: tuple[int, int] = (5, 5), shadow_color: tuple[int, int, int] = (0, 0, 0), blur: int = 5) -> Image.Image', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0018_add_drop_shadow() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'add_drop_shadow', 'is_async': False, 'signature': '(frame: Image.Image, object_bounds: tuple[int, int, int, int], shadow_offset: tuple[int, int] = (5, 5), shadow_color: tuple[int, int, int] = (0, 0, 0), blur: int = 5) -> Image.Image', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0018_add_drop_shadow() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'add_drop_shadow', 'is_async': False, 'signature': '(frame: Image.Image, object_bounds: tuple[int, int, int, int], shadow_offset: tuple[int, int] = (5, 5), shadow_color: tuple[int, int, int] = (0, 0, 0), blur: int = 5) -> Image.Image', 'occurrence': 1}, variant=2)


def test_function_snapshot__0019_create_speed_lines() -> None:
    assert_function_snapshot(SOURCE_FILE, 'create_speed_lines', {'qualname': 'create_speed_lines', 'is_async': False, 'signature': '(frame: Image.Image, position: tuple[int, int], direction: float, length: int = 50, count: int = 5, color: tuple[int, int, int] = (200, 200, 200)) -> Image.Image', 'occurrence': 1})


def test_behavior_positive_1__0019_create_speed_lines() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'create_speed_lines', 'is_async': False, 'signature': '(frame: Image.Image, position: tuple[int, int], direction: float, length: int = 50, count: int = 5, color: tuple[int, int, int] = (200, 200, 200)) -> Image.Image', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0019_create_speed_lines() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'create_speed_lines', 'is_async': False, 'signature': '(frame: Image.Image, position: tuple[int, int], direction: float, length: int = 50, count: int = 5, color: tuple[int, int, int] = (200, 200, 200)) -> Image.Image', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0019_create_speed_lines() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'create_speed_lines', 'is_async': False, 'signature': '(frame: Image.Image, position: tuple[int, int], direction: float, length: int = 50, count: int = 5, color: tuple[int, int, int] = (200, 200, 200)) -> Image.Image', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0019_create_speed_lines() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'create_speed_lines', 'is_async': False, 'signature': '(frame: Image.Image, position: tuple[int, int], direction: float, length: int = 50, count: int = 5, color: tuple[int, int, int] = (200, 200, 200)) -> Image.Image', 'occurrence': 1}, variant=2)


def test_function_snapshot__0020_create_screen_shake_offset() -> None:
    assert_function_snapshot(SOURCE_FILE, 'create_screen_shake_offset', {'qualname': 'create_screen_shake_offset', 'is_async': False, 'signature': '(intensity: int, frame_index: int) -> tuple[int, int]', 'occurrence': 1})


def test_behavior_positive_1__0020_create_screen_shake_offset() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'create_screen_shake_offset', 'is_async': False, 'signature': '(intensity: int, frame_index: int) -> tuple[int, int]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0020_create_screen_shake_offset() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'create_screen_shake_offset', 'is_async': False, 'signature': '(intensity: int, frame_index: int) -> tuple[int, int]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0020_create_screen_shake_offset() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'create_screen_shake_offset', 'is_async': False, 'signature': '(intensity: int, frame_index: int) -> tuple[int, int]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0020_create_screen_shake_offset() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'create_screen_shake_offset', 'is_async': False, 'signature': '(intensity: int, frame_index: int) -> tuple[int, int]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0021_apply_screen_shake() -> None:
    assert_function_snapshot(SOURCE_FILE, 'apply_screen_shake', {'qualname': 'apply_screen_shake', 'is_async': False, 'signature': '(frame: Image.Image, intensity: int, frame_index: int) -> Image.Image', 'occurrence': 1})


def test_behavior_positive_1__0021_apply_screen_shake() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'apply_screen_shake', 'is_async': False, 'signature': '(frame: Image.Image, intensity: int, frame_index: int) -> Image.Image', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0021_apply_screen_shake() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'apply_screen_shake', 'is_async': False, 'signature': '(frame: Image.Image, intensity: int, frame_index: int) -> Image.Image', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0021_apply_screen_shake() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'apply_screen_shake', 'is_async': False, 'signature': '(frame: Image.Image, intensity: int, frame_index: int) -> Image.Image', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0021_apply_screen_shake() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'apply_screen_shake', 'is_async': False, 'signature': '(frame: Image.Image, intensity: int, frame_index: int) -> Image.Image', 'occurrence': 1}, variant=2)
