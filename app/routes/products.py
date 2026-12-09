import os
import uuid
from decimal import Decimal
from flask import Blueprint, render_template, request, redirect, url_for, flash, current_app, jsonify
from werkzeug.utils import secure_filename
from app import db
from app.models import Product
from app.routes.auth import login_required
from app.catalogo_mundolimp import PRODUCTOS_MUNDOLIMP, ruta_imagen

products_bp = Blueprint('products', __name__)

BADGES = ['', 'mas-vendido', 'oferta', 'nuevo']

# Ya no se usan categorías ni presentaciones: cada producto se vende por litro.
CATEGORIA_UNICA = 'General'
PRESENTACION_LITROS = 'Litros'


def allowed_file(filename):
    allowed = current_app.config.get('ALLOWED_EXTENSIONS', {'png', 'jpg', 'jpeg', 'gif', 'webp'})
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in allowed


def save_image(file):
    """Guarda imagen subida con nombre único. Retorna el nombre de archivo o None."""
    if not file or file.filename == '':
        return None
    if not allowed_file(file.filename):
        return None
    try:
        ext = file.filename.rsplit('.', 1)[1].lower()
        unique_filename = f"{uuid.uuid4().hex}.{ext}"
        upload_folder = current_app.config.get('UPLOAD_FOLDER')
        os.makedirs(upload_folder, exist_ok=True)
        file_path = os.path.join(upload_folder, unique_filename)
        file.save(file_path)
        return unique_filename
    except Exception as e:
        current_app.logger.error(f"Error saving image: {e}")
        return None


def delete_image(filename):
    """Elimina imagen de la carpeta de uploads (las del catálogo oficial no se tocan)."""
    if not filename or '/' in filename:
        return
    try:
        upload_folder = current_app.config.get('UPLOAD_FOLDER')
        file_path = os.path.join(upload_folder, filename)
        if os.path.exists(file_path):
            os.remove(file_path)
    except Exception as e:
        current_app.logger.error(f"Error deleting image: {e}")


@products_bp.route('/')
@login_required
def list_products():
    search = request.args.get('buscar', '').strip()

    query = Product.query

    if search:
        term = f'%{search}%'
        query = query.filter(
            db.or_(
                Product.name.ilike(term),
                Product.description.ilike(term)
            )
        )

    products = query.order_by(Product.name.asc()).all()

    return render_template(
        'admin/products/list.html',
        products=products,
        search=search,
        total_catalogo=len(PRODUCTOS_MUNDOLIMP)
    )


@products_bp.route('/nuevo', methods=['GET', 'POST'])
@login_required
def new_product():
    if request.method == 'POST':
        try:
            name = request.form.get('name', '').strip()
            description = request.form.get('description', '').strip()
            price_str = request.form.get('price', '0').replace('.', '').replace(',', '.').strip()
            price = Decimal(price_str or '0')
            badge = request.form.get('badge', '').strip()
            stock = request.form.get('stock') == 'on'

            if not name:
                flash('El nombre del producto es obligatorio.', 'danger')
                return render_template('admin/products/form.html', badges=BADGES, product=None)

            # Subida de imagen
            image_filename = None
            if 'image' in request.files:
                image_filename = save_image(request.files['image'])

            product = Product(
                name=name,
                brand='Mundolimp',
                description=description or None,
                category=CATEGORIA_UNICA,
                presentation=PRESENTACION_LITROS,
                price=price,
                sale_price_usd=price,  # compatibilidad
                badge=badge if badge else None,
                stock=stock,
                image_filename=image_filename
            )
            db.session.add(product)
            db.session.commit()
            flash(f'Producto "{name}" agregado exitosamente al catálogo.', 'success')
            return redirect(url_for('products.list_products'))

        except Exception as e:
            db.session.rollback()
            flash(f'Error al crear el producto: {str(e)}', 'danger')

    return render_template('admin/products/form.html', badges=BADGES, product=None)


@products_bp.route('/<int:product_id>/editar', methods=['GET', 'POST'])
@login_required
def edit_product(product_id):
    product = Product.query.get_or_404(product_id)

    if request.method == 'POST':
        try:
            name = request.form.get('name', '').strip()
            description = request.form.get('description', '').strip()
            price_str = request.form.get('price', '0').replace('.', '').replace(',', '.').strip()
            price = Decimal(price_str or '0')
            badge = request.form.get('badge', '').strip()
            stock = request.form.get('stock') == 'on'

            if not name:
                flash('El nombre del producto es obligatorio.', 'danger')
                return render_template('admin/products/form.html', badges=BADGES, product=product)

            product.name = name
            product.description = description or None
            product.price = price
            product.sale_price_usd = price
            product.badge = badge if badge else None
            product.stock = stock

            # Manejo de nueva foto
            if 'image' in request.files and request.files['image'].filename != '':
                new_image = save_image(request.files['image'])
                if new_image:
                    if product.image_filename:
                        delete_image(product.image_filename)
                    product.image_filename = new_image

            db.session.commit()
            flash(f'Producto "{product.name}" actualizado correctamente.', 'success')
            return redirect(url_for('products.list_products'))

        except Exception as e:
            db.session.rollback()
            flash(f'Error al actualizar el producto: {str(e)}', 'danger')

    return render_template('admin/products/form.html', badges=BADGES, product=product)


@products_bp.route('/<int:product_id>/eliminar', methods=['POST'])
@login_required
def delete_product(product_id):
    product = Product.query.get_or_404(product_id)
    name = product.name
    try:
        from app.models import Sale
        Sale.query.filter_by(product_id=product.id).delete()
        if product.image_filename:
            delete_image(product.image_filename)
        db.session.delete(product)
        db.session.commit()
        flash(f'Producto "{name}" eliminado del catálogo.', 'info')
    except Exception as e:
        db.session.rollback()
        flash(f'Error al eliminar el producto: {str(e)}', 'danger')
    return redirect(url_for('products.list_products'))


@products_bp.route('/<int:product_id>/toggle-stock', methods=['POST'])
@login_required
def toggle_stock(product_id):
    product = Product.query.get_or_404(product_id)
    product.stock = not product.stock
    db.session.commit()
    estado = "Disponible" if product.stock else "Agotado"
    flash(f'Stock de "{product.name}" actualizado a {estado}.', 'success')
    return redirect(request.referrer or url_for('products.list_products'))


@products_bp.route('/reemplazar-catalogo', methods=['POST'])
@login_required
def replace_catalog():
    """Borra todos los productos cargados y carga los productos oficiales de MUNDOLIMP.

    - Los pedidos recibidos NO se borran: sus ítems conservan el nombre del producto.
    - Si hay ventas registradas (módulo de ventas) asociadas a productos, no se hace nada
      para no perder ese historial.
    """
    if request.form.get('confirmacion', '').strip().upper() != 'REEMPLAZAR':
        flash('Para reemplazar el catálogo escribí REEMPLAZAR en el cuadro de confirmación.', 'warning')
        return redirect(url_for('products.list_products'))

    try:
        from app.models import Sale, OrderItem

        ventas = Sale.query.count()
        if ventas:
            flash(f'No se reemplazó el catálogo: hay {ventas} ventas registradas asociadas a productos. '
                  'Avisale al desarrollador antes de continuar.', 'danger')
            return redirect(url_for('products.list_products'))

        # Solo se leen los datos necesarios (sin cargar los productos en la sesión)
        cantidad_anterior = Product.query.count()
        imagenes_viejas = [
            fila.image_filename
            for fila in db.session.query(Product.image_filename).filter(Product.image_filename.isnot(None))
        ]

        # Los pedidos quedan intactos: solo se desvinculan del producto que se borra
        OrderItem.query.filter(OrderItem.product_id.isnot(None)).update(
            {OrderItem.product_id: None}, synchronize_session=False
        )
        Product.query.delete(synchronize_session=False)

        for nombre, slug in PRODUCTOS_MUNDOLIMP:
            db.session.add(Product(
                name=nombre,
                brand='Mundolimp',
                category=CATEGORIA_UNICA,
                presentation=PRESENTACION_LITROS,
                price=Decimal('0'),
                sale_price_usd=Decimal('0'),
                image_filename=ruta_imagen(slug),
                stock=True,
                is_active=True
            ))

        db.session.commit()

        for filename in imagenes_viejas:
            delete_image(filename)

        flash(f'Catálogo reemplazado: se borraron {cantidad_anterior} productos y se cargaron '
              f'{len(PRODUCTOS_MUNDOLIMP)} productos nuevos.', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Error al reemplazar el catálogo: {str(e)}', 'danger')
    return redirect(url_for('products.list_products'))
