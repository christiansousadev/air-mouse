from air_mouse.arquivos import read_json
from air_mouse.mesa import Desk
from air_mouse.calibracao import map_point
import pytest


def test_gabarito():
    mesa = Desk("dados/exemplo/mesa.jsonl")
    mesa.advance(3100)
    assert mesa.summary() == read_json("dados/esperados/mesa.json")
    assert sum(e["evento"] == "pressionar" for e in mesa.log) == 1


def test_perda_da_mao():
    mesa = Desk("dados/exemplo/mesa.jsonl")
    mesa.advance(1600)
    assert mesa.mouse.pressed
    for t in (1625, 1875):
        mesa.observe(t, {"presente": False})
    assert mesa.mouse.paused and not mesa.mouse.pressed
    assert mesa.log[-1]["evento"] == "soltar"


def test_pincha_com_ruido():
    mesa = Desk(gain=1.5)
    mesa.mouse.paused = False
    for t, p in enumerate([0.20, 0.29, 0.38, 0.26, 0.45]):
        mesa.observe(35 * t, dict(pose="indicador", x=1, y=0, pinca=p))
    assert mesa.mouse.pos == (1000, 0)
    assert mesa.clicks == 1
    with pytest.raises(ValueError):
        map_point({"x": 1, "y": 0}, {"x": [0.5, 0.5], "y": [0, 1]})
