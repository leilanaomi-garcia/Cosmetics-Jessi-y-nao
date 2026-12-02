import os
from flask import Flask, render_template, request, redirect, url_for, session
from flask_sqlalchemy import SQLAlchemy
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.secret_key = 'clave_secreta_cosmetics_jessi_nao'

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///tienda.db'
app.config['UPLOAD_FOLDER'] = 'static/uploads'
db = SQLAlchemy(app)

class Producto(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(100), nullable=False)
    descripcion = db.Column(db.String(250), nullable=False)
    precio = db.Column(db.Float, nullable=False)
    stock = db.Column(db.Integer, nullable=False)
    imagenes = db.Column(db.String(500), nullable=False) # Guarda varias imágenes separadas por coma

class Pedido(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    cliente_nombre = db.Column(db.String(100), nullable=False)
    cliente_direccion = db.Column(db.String(250), nullable=False)
    productos_comprados = db.Column(db.String(500), nullable=False)
    total = db.Column(db.Float, nullable=False)

with app.app_context():
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    db.create_all()

@app.route('/')
def index():
    productos = Producto.query.all()
    carrito = session.get('carrito', [])
    cantidad_carrito = sum(item['cantidad'] for item in carrito)
    return render_template('index.html', productos=productos, cantidad_carrito=cantidad_carrito)

@app.route('/agregar', methods=['GET', 'POST'])
def agregar():
    if request.method == 'POST':
        nombre = request.form['nombre']
        descripcion = request.form['descripcion']
        precio = float(request.form['precio'])
        stock = int(request.form['stock'])
        
        # Recibir múltiples archivos de imagen
        archivos = request.files.getlist('imagenes')
        nombres_guardados = []

        for archivo in archivos:
            if archivo and archivo.filename != '':
                nombre_seguro = secure_filename(archivo.filename)
                ruta = os.path.join(app.config['UPLOAD_FOLDER'], nombre_seguro)
                archivo.save(ruta)
                nombres_guardados.append(nombre_seguro)

        texto_imagenes = ",".join(nombres_guardados) if nombres_guardados else "default.png"

        nuevo_prod = Producto(
            nombre=nombre, 
            descripcion=descripcion, 
            precio=precio, 
            stock=stock, 
            imagenes=texto_imagenes
        )
        db.session.add(nuevo_prod)
        db.session.commit()
        return redirect(url_for('index'))
        
    return render_template('agregar.html')

@app.route('/agregar_carrito/<int:id>', methods=['POST'])
def agregar_carrito(id):
    producto = Producto.query.get_or_404(id)
    carrito = session.get('carrito', [])

    encontrado = False
    for item in carrito:
        if item['id'] == id:
            if item['cantidad'] < producto.stock:
                item['cantidad'] += 1
            encontrado = True
            break

    if not encontrado and producto.stock > 0:
        carrito.append({
            'id': producto.id,
            'nombre': producto.nombre,
            'precio': producto.precio,
            'cantidad': 1
        })

    session['carrito'] = carrito
    return redirect(url_for('index'))

@app.route('/carrito')
def ver_carrito():
    carrito = session.get('carrito', [])
    total = sum(item['precio'] * item['cantidad'] for item in carrito)
    return render_template('carrito.html', carrito=carrito, total=total)

@app.route('/vaciar_carrito')
def vaciar_carrito():
    session.pop('carrito', None)
    return redirect(url_for('ver_carrito'))

@app.route('/finalizar_compra', methods=['POST'])
def finalizar_compra():
    carrito = session.get('carrito', [])
    if not carrito:
        return redirect(url_for('index'))

    cliente_nombre = request.form['cliente_nombre']
    cliente_direccion = request.form['cliente_direccion']
    
    resumen_productos = []
    total = 0

    for item in carrito:
        producto = Producto.query.get(item['id'])
        if producto and producto.stock >= item['cantidad']:
            producto.stock -= item['cantidad']
            total += item['precio'] * item['cantidad']
            resumen_productos.append(f"{item['nombre']} (x{item['cantidad']})")

    nuevo_pedido = Pedido(
        cliente_nombre=cliente_nombre,
        cliente_direccion=cliente_direccion,
        productos_comprados=", ".join(resumen_productos),
        total=total
    )
    db.session.add(nuevo_pedido)
    db.session.commit()

    session.pop('carrito', None)
    return render_template('confirmacion.html', pedido=nuevo_pedido)

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)