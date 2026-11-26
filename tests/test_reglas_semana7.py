import pytest

from app import validar, validar_precios
from informes import resumir


@pytest.fixture
def pedido_sintetico():
    """Pedido ficticio de papelería para una tienda en Neiva."""
    return {
        "articulo": "Cuaderno Peñón",
        "cantidad": "6",
        "fecha_entrega": "2026-11-28",
        "costo_unitario": "2000",
        "precio_unitario": "3500",
    }


@pytest.mark.parametrize(
    ("cambios", "esperado"),
    [
        # D01: encargo normal.
        pytest.param({}, ("Cuaderno Peñón", 6, "2026-11-28"), id="D01"),
        # D03: descripción de un carácter.
        pytest.param({"articulo": "Ñ"}, ("Ñ", 6, "2026-11-28"), id="D03"),
        # D04: último largo permitido.
        pytest.param({"articulo": "Ñ" * 120}, ("Ñ" * 120, 6, "2026-11-28"), id="D04"),
        # D08: primera cantidad válida.
        pytest.param({"cantidad": "1"}, ("Cuaderno Peñón", 1, "2026-11-28"), id="D08"),
        # D09: última cantidad válida.
        pytest.param(
            {"cantidad": "2147483647"}, ("Cuaderno Peñón", 2147483647, "2026-11-28"), id="D09"
        ),
        # D13: el último día de febrero de un año bisiesto es válido.
        pytest.param(
            {"fecha_entrega": "2028-02-29"}, ("Cuaderno Peñón", 6, "2028-02-29"), id="D13"
        ),
        # D14: el 28 de febrero de un año común sí se admite.
        pytest.param(
            {"fecha_entrega": "2027-02-28"}, ("Cuaderno Peñón", 6, "2027-02-28"), id="D14"
        ),
    ],
)
def test_datos_del_pedido(pedido_sintetico, cambios, esperado):
    assert validar({**pedido_sintetico, **cambios}) == esperado


@pytest.mark.parametrize(
    ("cambios", "mensaje"),
    [
        # D02: artículo vacío.
        pytest.param({"articulo": ""}, "descripción", id="D02"),
        # D05: primer largo de artículo fuera de rango.
        pytest.param({"articulo": "Ñ" * 121}, "descripción", id="D05"),
        # D06: cantidad negativa.
        pytest.param({"cantidad": "-1"}, "cantidad", id="D06"),
        # D07: último valor inválido antes del mínimo.
        pytest.param({"cantidad": "0"}, "cantidad", id="D07"),
        # D10: primera cantidad que excede el máximo.
        pytest.param({"cantidad": "2147483648"}, "cantidad", id="D10"),
        # D11: cantidad fraccionaria.
        pytest.param({"cantidad": "1.5"}, "cantidad", id="D11"),
        # D12: cantidad vacía.
        pytest.param({"cantidad": ""}, "cantidad", id="D12"),
        # D15: día inválido en año común.
        pytest.param({"fecha_entrega": "2027-02-29"}, "fecha", id="D15"),
        # D16: fecha vacía.
        pytest.param({"fecha_entrega": ""}, "fecha", id="D16"),
    ],
)
def test_datos_del_pedido_invalidos(pedido_sintetico, cambios, mensaje):
    with pytest.raises(ValueError, match=mensaje) as error:
        validar({**pedido_sintetico, **cambios})
    assert error.type is ValueError


@pytest.mark.parametrize(
    ("cambios", "esperado"),
    [
        # P01: ambos importes válidos.
        pytest.param({}, (2000, 3500), id="P01"),
        # P03: costo igual al mínimo.
        pytest.param({"costo_unitario": "0"}, (0, 3500), id="P03"),
        # P04: costo igual al máximo.
        pytest.param({"costo_unitario": "2147483647"}, (2147483647, 3500), id="P04"),
        # P07: precio igual al mínimo.
        pytest.param({"precio_unitario": "0"}, (2000, 0), id="P07"),
        # P08: precio igual al máximo.
        pytest.param({"precio_unitario": "2147483647"}, (2000, 2147483647), id="P08"),
    ],
)
def test_precios_validos(pedido_sintetico, cambios, esperado):
    assert validar_precios({**pedido_sintetico, **cambios}) == esperado


@pytest.mark.parametrize(
    ("cambios", "mensaje"),
    [
        # P02: costo inmediatamente inferior al mínimo.
        pytest.param({"costo_unitario": "-1"}, "entre 0", id="P02"),
        # P05: costo inmediatamente superior al máximo.
        pytest.param({"costo_unitario": "2147483648"}, "entre 0", id="P05"),
        # P06: precio inmediatamente inferior al mínimo.
        pytest.param({"precio_unitario": "-1"}, "entre 0", id="P06"),
        # P09: precio inmediatamente superior al máximo.
        pytest.param({"precio_unitario": "2147483648"}, "entre 0", id="P09"),
        # P10: costo fraccionario.
        pytest.param({"costo_unitario": "0.5"}, "pesos enteros", id="P10"),
        # P11: precio fraccionario.
        pytest.param({"precio_unitario": "0.5"}, "pesos enteros", id="P11"),
        # P12: costo vacío.
        pytest.param({"costo_unitario": ""}, "pesos enteros", id="P12"),
        # P13: precio vacío.
        pytest.param({"precio_unitario": ""}, "pesos enteros", id="P13"),
    ],
)
def test_precios_invalidos(pedido_sintetico, cambios, mensaje):
    with pytest.raises(ValueError, match=mensaje) as error:
        validar_precios({**pedido_sintetico, **cambios})
    assert error.type is ValueError


@pytest.fixture
def fila_sintetica(pedido_sintetico):
    """Fila de reporte con tipos SQLite y nombres sintéticos."""
    return {
        "articulo": pedido_sintetico["articulo"],
        "estado": "entregado",
        "cantidad": 2,
        "costo_unitario": 2000,
        "precio_unitario": 3500,
    }


def totales(articulo, pendientes, entregadas, reportadas, sin_precios, ventas, costo, ganancia):
    return {
        "articulo": articulo,
        "pendientes": pendientes,
        "entregadas": entregadas,
        "reportadas": reportadas,
        "sin_precios": sin_precios,
        "ventas": ventas,
        "costo": costo,
        "ganancia": ganancia,
    }


@pytest.mark.parametrize(
    ("cambios", "esperado"),
    [
        # R01: pendiente, los importes se ignoran aunque estén presentes.
        pytest.param(
            {"estado": "pendiente"}, totales("Cuaderno Peñón", 2, 0, 0, 0, 0, 0, 0), id="R01"
        ),
        # R02: entregado con los dos importes.
        pytest.param({}, totales("Cuaderno Peñón", 0, 2, 2, 0, 7000, 4000, 3000), id="R02"),
        # R03: entregado sin costo.
        pytest.param(
            {"costo_unitario": None}, totales("Cuaderno Peñón", 0, 2, 0, 2, 0, 0, 0), id="R03"
        ),
        # R04: entregado sin precio.
        pytest.param(
            {"precio_unitario": None}, totales("Cuaderno Peñón", 0, 2, 0, 2, 0, 0, 0), id="R04"
        ),
        # R05: entregado sin ambos importes.
        pytest.param(
            {"costo_unitario": None, "precio_unitario": None},
            totales("Cuaderno Peñón", 0, 2, 0, 2, 0, 0, 0),
            id="R05",
        ),
        # R06: ceros válidos, una entrega reportada.
        pytest.param(
            {"cantidad": 1, "costo_unitario": 0, "precio_unitario": 0},
            totales("Cuaderno Peñón", 0, 1, 1, 0, 0, 0, 0),
            id="R06",
        ),
        # R07: una pérdida se conserva como ganancia negativa.
        pytest.param(
            {"costo_unitario": 3500, "precio_unitario": 2000},
            totales("Cuaderno Peñón", 0, 2, 2, 0, 4000, 7000, -3000),
            id="R07",
        ),
    ],
)
def test_decisiones_del_resumen(fila_sintetica, cambios, esperado):
    assert resumir([{**fila_sintetica, **cambios}]) == [esperado]


@pytest.mark.parametrize(
    ("variantes", "esperado"),
    [
        # R00: no hay pedidos.
        pytest.param([], [], id="R00"),
        # R08: las diferencias de mayúsculas y espacios no crean otro producto.
        pytest.param(
            [{}, {"estado": "pendiente", "articulo": "  CUADERNO   PEÑÓN ", "cantidad": 1}],
            [totales("Cuaderno Peñón", 1, 2, 2, 0, 7000, 4000, 3000)],
            id="R08",
        ),
        # R09: el nombre con apóstrofo permanece y cada grupo conserva sus importes.
        pytest.param(
            [
                {"estado": "pendiente"},
                {
                    "articulo": "Agenda d'Ñapa",
                    "cantidad": 1,
                    "costo_unitario": 1200,
                    "precio_unitario": 2000,
                },
            ],
            [
                totales("Agenda d'Ñapa", 0, 1, 1, 0, 2000, 1200, 800),
                totales("Cuaderno Peñón", 2, 0, 0, 0, 0, 0, 0),
            ],
            id="R09",
        ),
    ],
)
def test_agrupacion_del_resumen(fila_sintetica, variantes, esperado):
    entradas = [{**fila_sintetica, **cambios} for cambios in variantes]
    assert resumir(entradas) == esperado


def test_fila_sin_articulo_lanza_key_error(fila_sintetica):
    # R10: una fila incompleta queda fuera del contrato.
    del fila_sintetica["articulo"]
    with pytest.raises(KeyError) as error:
        resumir([fila_sintetica])
    assert error.type is KeyError
    assert error.value.args == ("articulo",)
