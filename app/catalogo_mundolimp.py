"""
Catálogo oficial MUNDOLIMP: un producto por línea (sin presentaciones).

Cada producto se representa con la imagen de su bidón de 20 L y el cliente
indica cuántos litros quiere. Las imágenes están en
app/static/img/productos/<archivo>.webp
"""

# (nombre que ve el cliente, nombre del archivo de imagen sin extensión)
PRODUCTOS_MUNDOLIMP = [
    ('Alcohol al 70%', 'alcohol-al-70'),
    ('Alguicida', 'alguicida'),
    ('Cera Incolora', 'cera-incolora'),
    ('Cera Negra', 'cera-negra'),
    ('Cera Roja', 'cera-roja'),
    ('Clarificador', 'clarificador'),
    ('Desengrasante Amarillo', 'desengrasante-amarillo'),
    ('Desengrasante BB', 'desengrasante-bb'),
    ('Destapa Cañerias', 'destapa-canerias'),
    ('Detergente al 10%', 'detergente-al-10'),
    ('Detergente Institucional', 'detergente-institucional'),
    ('Echo en el Balde', 'echo-en-el-balde'),
    ('Esencia Bambu', 'esencia-bambu'),
    ('Esencia Cherry', 'esencia-cherry'),
    ('Esencia Chicle', 'esencia-chicle'),
    ('Esencia Citronela', 'esencia-citronela'),
    ('Esencia Lavanda', 'esencia-lavanda'),
    ('Esencia Limon', 'esencia-limon'),
    ('Esencia Lysoform', 'esencia-lysoform'),
    ('Esencia Marino', 'esencia-marino'),
    ('Esencia Menta', 'esencia-menta'),
    ('Esencia Papaya', 'esencia-papaya'),
    ('Esencia Pino', 'esencia-pino'),
    ('Esencia Primavera', 'esencia-primavera'),
    ('Esencia Procenex / Espadol', 'esencia-procenex-espadol'),
    ('Espanta Perro y Gatos', 'espanta-perro-y-gatos'),
    ('Fluido Desinfectante', 'fluido-desinfectante'),
    ('Hipoclorito de Sodio', 'hipoclorito-de-sodio'),
    ('Jabon Liquido Azul', 'jabon-liquido-azul'),
    ('Jabon Liquido Verde', 'jabon-liquido-verde'),
    ('Jabon Premium', 'jabon-premium'),
    ('Kaotrina', 'kaotrina'),
    ('Lavandina Concentrada', 'lavandina-concentrada'),
    ('Lavandina Ropa Blanca', 'lavandina-ropa-blanca'),
    ('Lavandina Ropa Color', 'lavandina-ropa-color'),
    ('Limpia Tapizado', 'limpia-tapizado'),
    ('Limpia Vidrios', 'limpia-vidrios'),
    ('Limpiador Cif', 'limpiador-cif'),
    ('Limpiador de Pisos Cherry', 'limpiador-de-pisos-cherry'),
    ('Limpiador de Pisos Citronella', 'limpiador-de-pisos-citronella'),
    ('Limpiador de Pisos Lavanda', 'limpiador-de-pisos-lavanda'),
    ('Limpiador de Pisos Lysoform', 'limpiador-de-pisos-lysoform'),
    ('Limpiador de Pisos Marino', 'limpiador-de-pisos-marino'),
    ('Limpiador de Pisos Menta', 'limpiador-de-pisos-menta'),
    ('Limpiador de Pisos Papaya', 'limpiador-de-pisos-papaya'),
    ('Limpiador de Pisos Primavera', 'limpiador-de-pisos-primavera'),
    ('Limpiador Multiuso', 'limpiador-multiuso'),
    ('Limpimax', 'limpimax'),
    ('Mekasil', 'mekasil'),
    ('Mekasil Super', 'mekasil-super'),
    ('Mister Musculo', 'mister-musculo'),
    ('Perfume Textil Cocovai', 'perfume-textil-cocovai'),
    ('Perfume Textil Coniglio', 'perfume-textil-coniglio'),
    ('Perfume Textil Sandia Melon', 'perfume-textil-sandia-melon'),
    ('Quita Sarro', 'quita-sarro'),
    ('Renovador de Caucho Premium', 'renovador-de-caucho-premium'),
    ('Shampoo Manos Manzana', 'shampoo-manos-manzana'),
    ('Shampoo Manos Neutro', 'shampoo-manos-neutro'),
    ('Shampoo Manos Rosas', 'shampoo-manos-rosas'),
    ('Shampoo Manos Vainilla', 'shampoo-manos-vainilla'),
    ('Shampoo Mascotas', 'shampoo-mascotas'),
    ('Shampoo Siliconado', 'shampoo-siliconado'),
    ('Shampoo Teflonado', 'shampoo-teflonado'),
    ('Silicona en Crema', 'silicona-en-crema'),
    ('Soda Caustica', 'soda-caustica'),
    ('Soda Liquida al 25%', 'soda-liquida-al-25'),
    ('Suavizante Amarillo', 'suavizante-amarillo'),
    ('Suavizante Amarillo Doble Perfume', 'suavizante-amarillo-doble-perfume'),
    ('Suavizante Blanco', 'suavizante-blanco'),
    ('Suavizante Blanco Doble Perfume', 'suavizante-blanco-doble-perfume'),
    ('Suavizante Celeste', 'suavizante-celeste'),
    ('Suavizante Celeste Doble Perfume', 'suavizante-celeste-doble-perfume'),
    ('Suavizante Neutro', 'suavizante-neutro'),
    ('Suavizante Rosado', 'suavizante-rosado'),
    ('Suavizante Rosado Doble Perfume', 'suavizante-rosado-doble-perfume'),
    ('Sulfonico', 'sulfonico'),
]

CARPETA_IMAGENES = 'img/productos'


def ruta_imagen(slug):
    """Ruta de la imagen dentro de /static."""
    return f'{CARPETA_IMAGENES}/{slug}.webp'
