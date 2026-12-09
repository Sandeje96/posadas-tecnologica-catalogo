"""
Integración con el sistema de Gestión de Pedidos de MUNDOLIMP.

Cada pedido de la tienda se envía a la bandeja "Pedidos Web" del usuario VENTAS
en gestion_pedidos. Desde ahí VENTAS arma la proforma y recién después lo pasa a
Fábrica: la tienda nunca manda pedidos directo a Fábrica.

Variables de entorno (Railway):
    GESTION_PEDIDOS_URL      URL base, ej. https://gestionpedidos-production.up.railway.app
    GESTION_PEDIDOS_API_KEY  la misma clave que CATALOGO_API_KEY en gestion_pedidos

Estados del pedido en la tienda (Order.gestion_estado):
    None        pedido anterior a la integración (no se envía)
    'pendiente' todavía no se pudo enviar (se reintenta solo)
    'enviado'   ya está en la bandeja de VENTAS
"""

import json
import os
import urllib.error
import urllib.request
from datetime import datetime

from flask import current_app

from app import db

TIMEOUT_SEGUNDOS = 6


def configurada():
    return bool(os.environ.get('GESTION_PEDIDOS_URL') and os.environ.get('GESTION_PEDIDOS_API_KEY'))


def _payload(order):
    return {
        'numero': order.order_number,
        'id': order.id,
        'fecha': order.created_at.isoformat() if order.created_at else None,
        'cliente': {
            'nombre': order.customer_name,
            'telefono': order.customer_phone,
            'direccion': order.customer_address,
            'ciudad': order.customer_city,
            'notas': order.notes,
        },
        'items': [
            {'producto_nombre': item.product_name, 'litros': int(item.quantity)}
            for item in order.items
        ],
    }


def enviar_pedido(order):
    """Envía un pedido. Actualiza gestion_estado / gestion_error y hace commit.

    Nunca lanza excepciones: si falla, el pedido queda 'pendiente' para reintentar.
    Devuelve True si quedó enviado.
    """
    if order.gestion_estado not in ('pendiente', None):
        return order.gestion_estado == 'enviado'

    if not configurada():
        order.gestion_estado = 'pendiente'
        order.gestion_error = 'Integración sin configurar (faltan GESTION_PEDIDOS_URL / GESTION_PEDIDOS_API_KEY).'
        db.session.commit()
        return False

    url = os.environ['GESTION_PEDIDOS_URL'].rstrip('/') + '/api/pedidos-web'
    cuerpo = json.dumps(_payload(order)).encode('utf-8')
    solicitud = urllib.request.Request(url, data=cuerpo, method='POST', headers={
        'Content-Type': 'application/json',
        'X-API-Key': os.environ['GESTION_PEDIDOS_API_KEY'],
    })

    error = None
    try:
        with urllib.request.urlopen(solicitud, timeout=TIMEOUT_SEGUNDOS) as respuesta:
            datos = json.loads(respuesta.read().decode('utf-8') or '{}')
            if not datos.get('ok'):
                error = datos.get('error') or 'Respuesta inesperada de Gestión de Pedidos.'
    except urllib.error.HTTPError as e:
        try:
            detalle = json.loads(e.read().decode('utf-8') or '{}').get('error')
        except Exception:
            detalle = None
        error = f'HTTP {e.code}: {detalle or e.reason}'
    except Exception as e:  # sin conexión, timeout, DNS...
        error = f'No se pudo conectar: {e}'

    if error:
        order.gestion_estado = 'pendiente'
        order.gestion_error = error[:500]
        current_app.logger.warning(f'Pedido {order.order_number} no enviado a Gestión de Pedidos: {error}')
    else:
        order.gestion_estado = 'enviado'
        order.gestion_error = None
        order.gestion_enviado_at = datetime.utcnow()
    db.session.commit()
    return error is None


def reintentar_pendientes(limite=10):
    """Reintenta los pedidos que quedaron pendientes (los más viejos primero)."""
    from app.models import Order
    if not configurada():
        return 0
    enviados = 0
    pendientes = (Order.query.filter(Order.gestion_estado == 'pendiente')
                  .order_by(Order.created_at.asc()).limit(limite).all())
    for order in pendientes:
        if enviar_pedido(order):
            enviados += 1
    return enviados
