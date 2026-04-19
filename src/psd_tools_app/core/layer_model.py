from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass, field
from typing import Any


@dataclass(slots=True)
class BBox:
    left: float
    top: float
    right: float
    bottom: float

    @classmethod
    def from_sequence(cls, values: Iterable[float]) -> BBox:
        left, top, right, bottom = values
        return cls(float(left), float(top), float(right), float(bottom))

    @property
    def width(self) -> float:
        return max(0.0, self.right - self.left)

    @property
    def height(self) -> float:
        return max(0.0, self.bottom - self.top)

    @property
    def center_x(self) -> float:
        return self.left + self.width / 2

    @property
    def center_y(self) -> float:
        return self.top + self.height / 2

    def to_list(self) -> list[float]:
        return [self.left, self.top, self.right, self.bottom]


@dataclass(slots=True)
class LayerNode:
    layer_id: str
    original_name: str
    kind: str
    visible: bool
    bbox: BBox
    current_name: str | None = None
    children: list[LayerNode] = field(default_factory=list)
    export_image: bool = True
    source: Any | None = field(default=None, repr=False)

    def __post_init__(self) -> None:
        if self.current_name is None:
            self.current_name = self.original_name

    @property
    def name(self) -> str:
        return self.current_name or self.original_name

    @property
    def has_children(self) -> bool:
        return bool(self.children)

    def walk(self) -> Iterable[LayerNode]:
        yield self
        for child in self.children:
            yield from child.walk()


@dataclass(frozen=True, slots=True)
class CanvasSize:
    width: float
    height: float
