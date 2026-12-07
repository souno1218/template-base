"""道具のテストで共通の設定。"""

from __future__ import annotations

import pytest


@pytest.fixture(autouse=True)
def _python_utf8_mode(monkeypatch: pytest.MonkeyPatch) -> None:
    """テストで動かす道具 (Python) を、check.py から動かすときと同じ UTF-8 モードにする。

    Windows の既定の文字コード (cp1252 など) では、道具が日本語を出力できない。
    テストの側は、道具の出力を UTF-8 で読む (subprocess の encoding="utf-8")。
    """
    monkeypatch.setenv("PYTHONUTF8", "1")
