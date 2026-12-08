from decimal import Decimal
from enum import Enum
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, field_validator


TextoNoVacio = Annotated[str, Field(min_length=1)]


class ModeloValidado(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    producto_id: int = Field(gt=0)
    cantidad: int = Field(ge=1, le=50)


class MensajeEntrada(ModeloValidado):
    cliente_id: TextoNoVacio
    texto: TextoNoVacio


class _DatosProducto(ModeloValidado):
    sku: TextoNoVacio
    nombre: TextoNoVacio
    descripcion: TextoNoVacio
    precio: Decimal = Field(gt=0, decimal_places=2)
    stock: int = Field(ge=0, strict=True)

    @field_validator("precio", mode="before")
    @classmethod
    def validar_precio_decimal(cls, valor: object) -> object:
        if isinstance(valor, float):
            raise ValueError("El precio debe proporcionarse como Decimal, no float")
        return valor


class NuevoProducto(_DatosProducto):
    pass


class Producto(_DatosProducto):
    pass


class ItemPedido(ModeloValidado):
    sku: TextoNoVacio
    cantidad: int = Field(ge=1, le=50, strict=True)


class EstadoPedido(str, Enum):
    pendiente = "pendiente"
    confirmado = "confirmado"
    cancelado = "cancelado"


class Pedido(ModeloValidado):
    cliente_id: TextoNoVacio
    items: list[ItemPedido] = Field(min_length=1)
    estado: EstadoPedido = EstadoPedido.pendiente


class SolicitudPedidoIA(ModeloValidado):
    items: list[ItemPedido] = Field(min_length=1)
