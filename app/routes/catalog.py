from decimal import Decimal
from datetime import datetime
from flask import Blueprint, render_template, request, jsonify, current_app
from app import db
from app.models import Product, Order, OrderItem, Setting

catalog_bp = Blueprint('catalog', __name__)

# Los productos se venden por litro: el cliente elige el producto y escribe cuántos litros quiere.
# Por ahora no se muestran precios; el administrativo le envía la proforma al cliente.
PRESENTACION_LITROS = 'Litros'


def _render_catalog(public_view=False):
    buscar = request.args.get('buscar', '').strip()

    query = Product.query.filter(
        db.or_(Product.is_active == True, Product.is_active == None)
    )

    if buscar:
        search_term = f'%{buscar}%'
        query = query.filter(
            db.or_(
                Product.name.ilike(search_term),
                Product.description.ilike(search_term)
            )
        )

    products = query.order_by(Product.stock.desc(), Product.name.asc()).all()

    return render_template(
        'catalog/index.html',
        products=products,
        search_query=buscar,
        public_view=public_view
    )


@catalog_bp.route('/')
def index():
    return _render_catalog(public_view=False)


@catalog_bp.route('/catalogo')
def public_catalog():
    """Vista pública del catálogo para clientes."""
    return _render_catalog(public_view=True)


@catalog_bp.route('/producto/<int:product_id>')
def product_detail(product_id):
    """Devuelve datos de un producto en formato JSON para el modal."""
    product = Product.query.get_or_404(product_id)

    return jsonify({
        'id': product.id,
        'name': product.name,
        'description': product.description or '',
        'stock': bool(product.stock),
        'badge': product.badge or '',
        'image_url': product.image_url or ''
    })


def _litros_validos(valor):
    """Devuelve la cantidad de litros como entero >= 1, o None si no es válida."""
    try:
        texto = str(valor).strip()
        if not texto.isdigit():
            return None
        litros = int(texto)
        return litros if litros >= 1 else None
    except (TypeError, ValueError):
        return None


@catalog_bp.route('/checkout', methods=['POST'])
def checkout():
    """
    Recibe el pedido del carrito del cliente y lo guarda en la base de datos.
    """
    data = request.get_json(silent=True)
    if not data:
        data = request.form

    if not data:
        return jsonify({'success': False, 'error': 'No se recibieron datos del pedido.'}), 400

    customer_name = (data.get('customer_name') or '').strip()
    customer_phone = (data.get('customer_phone') or '').strip()
    customer_address = (data.get('customer_address') or '').strip()
    customer_city = (data.get('customer_city') or '').strip()
    notes = (data.get('customer_notes') or data.get('notes') or '').strip()
    items_data = data.get('items', [])

    if not customer_name:
        return jsonify({'success': False, 'error': 'El nombre o comercio es obligatorio.'}), 400
    if not customer_phone:
        return jsonify({'success': False, 'error': 'El teléfono de contacto es obligatorio.'}), 400
    if not customer_address:
        return jsonify({'success': False, 'error': 'La dirección de entrega es obligatoria.'}), 400
    if not items_data:
        return jsonify({'success': False, 'error': 'El pedido no tiene ningún producto cargado.'}), 400

    try:
        # Generar número de pedido único con formato ML-AAAA-XXXX
        year_now = datetime.utcnow().year
        total_prev = Order.query.count() + 1
        order_number = f"ML-{year_now}-{total_prev:04d}"

        total_pedido = Decimal('0')

        nuevo_pedido = Order(
            order_number=order_number,
            customer_name=customer_name,
            customer_phone=customer_phone,
            customer_address=customer_address,
            customer_city=customer_city or 'Posadas',
            notes=notes or None,
            total_amount=Decimal('0'),
            status='pendiente',
            gestion_estado='pendiente'  # se envía a la bandeja de VENTAS en Gestión de Pedidos
        )
        db.session.add(nuevo_pedido)
        db.session.flush()

        items_validos = 0
        for item in items_data:
            litros = _litros_validos(item.get('quantity'))
            if litros is None:
                db.session.rollback()
                return jsonify({'success': False, 'error': 'La cantidad de litros debe ser un número entero mayor o igual a 1.'}), 400

            p_id = item.get('product_id')
            real_product = Product.query.get(p_id) if p_id else None
            if real_product:
                p_name = real_product.name
            else:
                p_id = None
                p_name = (item.get('product_name') or 'Producto Mundolimp').strip()[:200]

            # Sin precios por ahora: el administrativo envía la proforma al cliente.
            order_item = OrderItem(
                order_id=nuevo_pedido.id,
                product_id=p_id,
                product_name=p_name,
                presentation=PRESENTACION_LITROS,
                quantity=Decimal(litros),
                unit_price=Decimal('0'),
                subtotal=Decimal('0')
            )
            db.session.add(order_item)
            items_validos += 1

        nuevo_pedido.total_amount = total_pedido
        db.session.commit()

        # Enviar a Gestión de Pedidos. Si falla, el pedido igual queda guardado acá
        # como 'pendiente' y se reintenta en el próximo pedido o desde el panel.
        try:
            from app.integracion_gestion import enviar_pedido, reintentar_pendientes
            # Si este se envió bien, Gestión de Pedidos está en línea: se aprovecha para
            # mandar hasta 3 que hayan quedado pendientes. Si falló, no se insiste
            # para no hacer esperar al cliente.
            if enviar_pedido(nuevo_pedido):
                reintentar_pendientes(limite=3)
        except Exception as e_envio:
            db.session.rollback()
            current_app.logger.error(f'Error enviando pedido a Gestión de Pedidos: {e_envio}')

        return jsonify({
            'success': True,
            'order_id': nuevo_pedido.id,
            'order_number': nuevo_pedido.order_number,
            'items': items_validos,
            'customer_name': customer_name
        })

    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': f'Error al guardar pedido: {str(e)}'}), 500
