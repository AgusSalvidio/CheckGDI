"""Redraws a canvas from scratch while keeping its text items. Creating a text item is slow with Tk on
Linux (a few milliseconds each) and a gauge has a dozen of them, so redrawing every one on each reading
makes the previews stutter there; changing an existing text item is nearly free."""

import tkinter as tk
import weakref

SHAPE_TAG = "redrawn"
TEXT_TAG = "reused"

_painters: "weakref.WeakKeyDictionary[tk.Canvas, ReusingCanvas]" = weakref.WeakKeyDictionary()


class ReusingCanvas:
    """Stands in for a canvas while one picture is drawn on it, between `begin()` and `end()`. Shapes are
    drawn again; the n-th text of the picture reuses the n-th text item of the previous one. Once the
    picture is done, its items are stacked in the order they were drawn in, as a plain redraw would."""

    def __init__(self, canvas: tk.Canvas) -> None:
        self._canvas = canvas
        self._texts: list[int] = []
        self._textOptions: dict[int, dict] = {}
        self._drawn: list[int] = []
        self._textsUsed = 0

    @classmethod
    def on(cls, canvas: tk.Canvas) -> "ReusingCanvas":
        """The one painter of this canvas, which knows the text items of its last picture."""
        if canvas not in _painters:
            _painters[canvas] = cls(canvas)
        return _painters[canvas]

    def begin(self) -> None:
        self._canvas.delete(SHAPE_TAG)
        self._drawn = []
        self._textsUsed = 0

    def end(self) -> None:
        for item in self._texts[self._textsUsed:]:
            self._canvas.delete(item)
            del self._textOptions[item]
        del self._texts[self._textsUsed:]
        for item in self._drawn:
            self._canvas.tag_raise(item)

    def create_text(self, *coords, **options) -> int:
        if self._textsUsed < len(self._texts):
            item = self._reusedText(self._texts[self._textsUsed], coords, options)
        else:
            item = self._newText(coords, options)
            self._texts.append(item)
        self._textsUsed += 1
        self._drawn.append(item)
        return item

    def create_line(self, *coords, **options) -> int:
        return self._shape(self._canvas.create_line, coords, options)

    def create_oval(self, *coords, **options) -> int:
        return self._shape(self._canvas.create_oval, coords, options)

    def create_polygon(self, *coords, **options) -> int:
        return self._shape(self._canvas.create_polygon, coords, options)

    def create_rectangle(self, *coords, **options) -> int:
        return self._shape(self._canvas.create_rectangle, coords, options)

    def _shape(self, create, coords, options) -> int:
        item = create(*coords, tags=SHAPE_TAG, **options)
        self._drawn.append(item)
        return item

    def _newText(self, coords, options) -> int:
        item = self._canvas.create_text(*coords, tags=TEXT_TAG, **options)
        self._textOptions[item] = dict(options)
        return item

    def _reusedText(self, item: int, coords, options) -> int:
        previous = self._textOptions[item]
        if previous.keys() != options.keys():
            # An option it had and this text doesn't would keep its old value instead of the default.
            index = self._texts.index(item)
            self._canvas.delete(item)
            del self._textOptions[item]
            item = self._newText(coords, options)
            self._texts[index] = item
            return item
        self._canvas.coords(item, *coords)
        changed = {name: value for name, value in options.items() if previous[name] != value}
        if changed:
            self._canvas.itemconfigure(item, **changed)
            previous.update(changed)
        return item
