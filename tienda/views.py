from django.shortcuts import render, redirect, get_object_or_404
from .models import Producto, Orden

def index(request):
    productos = Producto.objects.all()
    return render(request, 'tienda/index.html', {'productos': productos})

def agregar_carrito(request, producto_id):
    carrito = request.session.get('carrito', {})
    producto_id_str = str(producto_id)
    
    if producto_id_str in carrito:
        carrito[producto_id_str] += 1
    else:
        carrito[producto_id_str] = 1
        
    request.session['carrito'] = carrito
    return redirect('index')

def ver_carrito(request):
    carrito = request.session.get('carrito', {})
    productos_carrito = []
    total = 0
    
    for prod_id, cantidad in carrito.items():
        producto = get_object_or_404(Producto, id=prod_id)
        subtotal = producto.precio * cantidad
        total += subtotal
        productos_carrito.append({'producto': producto, 'cantidad': cantidad, 'subtotal': subtotal})
        
    return render(request, 'tienda/carrito.html', {'items': productos_carrito, 'total': total})

def checkout(request):
    if request.method == 'POST':
        carrito = request.session.get('carrito', {})
        total = 0
        items_a_comprar = []
        
        for prod_id, cantidad in carrito.items():
            producto = get_object_or_404(Producto, id=prod_id)
            if producto.stock < cantidad:
                return render(request, 'tienda/carrito.html', {'error': f'Stock insuficiente para {producto.nombre}'})
            total += producto.precio * cantidad
            items_a_comprar.append((producto, cantidad))
            
        orden = Orden.objects.create(
            nombre_cliente=request.POST.get('nombre'),
            direccion=request.POST.get('direccion'),
            telefono=request.POST.get('telefono'),
            total=total
        )
        
        for producto, cantidad in items_a_comprar:
            producto.stock -= cantidad
            producto.save()
            
        request.session['carrito'] = {}
        return render(request, 'tienda/confirmacion.html', {'orden': orden})
        
    return redirect('ver_carrito')