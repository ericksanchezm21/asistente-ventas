from decimal import Decimal

import pytest
from pydantic import ValidationError

from asistente_ventas.modelos import (
    ItemPedido,
    MensajeEntrada,
    ModeloValidado,
    NuevoProducto,
    EstadoPedido,
    Pedido,
    Producto,
    SolicitudPedidoIA,
)


@pytest.mark.parametrize("tipo_producto", [NuevoProducto, Producto])
def test_producto_valido_conserva_precio_decimal_y_stock_cero(tipo_producto):
    producto = tipo_producto(
        producto_id=1,
        cantidad=1,
        sku="TEST-CABLE",
        nombre="Cable USB",
        descripcion="Cable trenzado",
        precio=Decimal("12.50"),
        stock=0,
    )

    assert producto.precio == Decimal("12.50")
    assert isinstance(producto.precio, Decimal)
    assert producto.stock == 0


@pytest.mark.parametrize(
    ("tipo_producto", "datos"),
    [
        (
            tipo_producto,
            datos,
        )
        for tipo_producto in (NuevoProducto, Producto)
        for datos in (
            {
                "sku": "",
                "producto_id": 1,
                "cantidad": 1,
                "nombre": "Cable",
                "descripcion": "Cable trenzado",
                "precio": Decimal("12.50"),
                "stock": 1,
            },
            {
                "sku": "TEST-CABLE",
                "producto_id": 1,
                "cantidad": 1,
                "nombre": "   ",
                "descripcion": "Cable trenzado",
                "precio": Decimal("12.50"),
                "stock": 1,
            },
            {
                "sku": "TEST-CABLE",
                "producto_id": 1,
                "cantidad": 1,
                "nombre": "Cable",
                "descripcion": "   ",
                "precio": Decimal("12.50"),
                "stock": 1,
            },
            {
                "sku": "TEST-CABLE",
                "producto_id": 1,
                "cantidad": 1,
                "nombre": "Cable",
                "descripcion": "Cable trenzado",
                "precio": Decimal("12.50"),
                "stock": 1,
                "campo_extra": "no permitido",
            },
            {
                "sku": "TEST-CABLE",
                "producto_id": 1,
                "cantidad": 1,
                "nombre": "Cable",
                "descripcion": "Cable trenzado",
                "precio": Decimal("0"),
                "stock": 1,
            },
            {
                "sku": "TEST-CABLE",
                "producto_id": 1,
                "cantidad": 1,
                "nombre": "Cable",
                "descripcion": "Cable trenzado",
                "precio": Decimal("-1.001"),
                "stock": 1,
            },
            {
                "sku": "TEST-CABLE",
                "producto_id": 1,
                "cantidad": 1,
                "nombre": "Cable",
                "descripcion": "Cable trenzado",
                "precio": Decimal("12.501"),
                "stock": 1,
            },
            {
                "sku": "TEST-CABLE",
                "producto_id": 1,
                "cantidad": 1,
                "nombre": "Cable",
                "descripcion": "Cable trenzado",
                "precio": 12.5,
                "stock": 1,
            },
            {
                "sku": "TEST-CABLE",
                "producto_id": 1,
                "cantidad": 1,
                "nombre": "Cable",
                "descripcion": "Cable trenzado",
                "precio": Decimal("12.50"),
                "stock": -1,
            },
        )
    ],
)
def test_producto_rechaza_datos_invalidos(tipo_producto, datos):
    with pytest.raises(ValidationError):
        tipo_producto(**datos)


@pytest.mark.parametrize("cantidad", [1, 50])
def test_solicitud_ia_acepta_cantidades_dentro_del_limite(cantidad):
    solicitud = SolicitudPedidoIA(
        producto_id=1,
        cantidad=cantidad,
        items=[{"producto_id": 1, "sku": "TEST-CABLE", "cantidad": cantidad}],
    )

    assert solicitud.items[0].cantidad == cantidad


@pytest.mark.parametrize("cantidad", [0, -1, 51, 1.5])
def test_solicitud_ia_rechaza_cantidad_fuera_del_limite(cantidad):
    with pytest.raises(ValidationError):
        SolicitudPedidoIA(
            producto_id=1,
            cantidad=1,
            items=[
                {"producto_id": 1, "sku": "TEST-CABLE", "cantidad": cantidad}
            ],
        )


def test_pedido_de_negocio_acepta_cliente_e_items_sin_total():
    pedido = Pedido(
        producto_id=1,
        cantidad=2,
        cliente_id="test:1",
        items=[{"producto_id": 1, "sku": "TEST-CABLE", "cantidad": 2}],
    )

    assert len(pedido.items) == 1
    assert not hasattr(pedido, "total")
    assert pedido.estado is EstadoPedido.pendiente


@pytest.mark.parametrize("estado", list(EstadoPedido))
def test_pedido_acepta_estados_definidos_en_el_modelo(estado):
    pedido = Pedido(
        producto_id=1,
        cantidad=1,
        cliente_id="test:1",
        items=[{"producto_id": 1, "sku": "TEST-CABLE", "cantidad": 1}],
        estado=estado,
    )

    assert pedido.estado is estado


def test_pedido_rechaza_estado_no_definido_en_el_modelo():
    with pytest.raises(ValidationError):
        Pedido(
            producto_id=1,
            cantidad=1,
            cliente_id="test:1",
            items=[{"producto_id": 1, "sku": "TEST-CABLE", "cantidad": 1}],
            estado="en_proceso",
        )


@pytest.mark.parametrize(
    ("tipo_pedido", "datos"),
    [
        (
            Pedido,
            {
                "producto_id": 1,
                "cantidad": 1,
                "cliente_id": "test:1",
                "items": [],
            },
        ),
        (
            Pedido,
            {
                "producto_id": 1,
                "cantidad": 1,
                "cliente_id": "test:1",
                "items": [
                    {"producto_id": 1, "sku": "TEST-CABLE", "cantidad": 1}
                ],
                "total": "12.50",
            },
        ),
        (
            SolicitudPedidoIA,
            {
                "producto_id": 1,
                "cantidad": 1,
                "items": [
                    {"producto_id": 1, "sku": "TEST-CABLE", "cantidad": 1}
                ],
                "cliente_id": "test:1",
            },
        ),
        (
            SolicitudPedidoIA,
            {
                "producto_id": 1,
                "cantidad": 1,
                "items": [
                    {"producto_id": 1, "sku": "TEST-CABLE", "cantidad": 1}
                ],
                "total": "12.50",
            },
        ),
        (
            SolicitudPedidoIA,
            {
                "producto_id": 1,
                "cantidad": 1,
                "items": [
                    {
                        "producto_id": 1,
                        "sku": "TEST-CABLE",
                        "cantidad": 1,
                        "precio": "12.50",
                    }
                ],
            },
        ),
    ],
)
def test_pedido_rechaza_vacio_o_campos_no_autorizados(tipo_pedido, datos):
    with pytest.raises(ValidationError):
        tipo_pedido(**datos)


def test_mensaje_entrada_valida_cliente_y_texto_del_canal():
    mensaje = MensajeEntrada(
        producto_id=1,
        cantidad=1,
        cliente_id="test:1",
        texto="Busco un cable",
    )

    assert mensaje.cliente_id == "test:1"
    assert mensaje.texto == "Busco un cable"


@pytest.mark.parametrize(
    "datos",
    [
        {"producto_id": 1, "cantidad": 1, "cliente_id": "", "texto": "Hola"},
        {"producto_id": 1, "cantidad": 1, "cliente_id": "test:1", "texto": "   "},
    ],
)
def test_mensaje_entrada_rechaza_campos_vacios(datos):
    with pytest.raises(ValidationError):
        MensajeEntrada(**datos)


@pytest.mark.parametrize("producto_id", [0, -1])
def test_modelo_validado_rechaza_producto_id_no_positivo(producto_id):
    with pytest.raises(ValidationError):
        ModeloValidado(producto_id=producto_id, cantidad=1)


@pytest.mark.parametrize("cantidad", [0, -1, 51])
def test_modelo_validado_rechaza_cantidad_fuera_del_limite(cantidad):
    with pytest.raises(ValidationError):
        ModeloValidado(producto_id=1, cantidad=cantidad)
