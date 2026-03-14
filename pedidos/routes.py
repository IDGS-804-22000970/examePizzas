from . import pedidos
from flask import render_template, request, redirect, url_for, flash, session
from models import db, Cliente, Pizza, Pedido, DetallePedido
import forms

PRECIOS = {'Chica': 40, 'Mediana': 80, 'Grande': 120}
PRECIO_INGREDIENTE = 10

@pedidos.route("/pedidos/nuevo", methods=['GET', 'POST'])
def nuevo():
    form_cliente = forms.ClienteForm(request.form)
    form_pizza = forms.PizzaForm(request.form)

    if 'carrito' not in session:
        session['carrito'] = []

    if request.method == 'POST':
        accion = request.form.get('accion', '')
        carrito = session.get('carrito', [])

        if accion == 'agregar':
            tamano = request.form.get('tamano', '')
            ingredientes = request.form.getlist('ingredientes')
            cantidad_str = request.form.get('cantidad', '0')

            if not tamano or tamano == '':
                flash('Selecciona un tamaño de pizza.', 'error')
            elif not cantidad_str.isdigit() or int(cantidad_str) < 1:
                flash('Ingresa una cantidad válida.', 'error')
            else:
                cantidad = int(cantidad_str)
                precio_base = PRECIOS.get(tamano, 0)
                precio_ingredientes = len(ingredientes) * PRECIO_INGREDIENTE
                subtotal = (precio_base + precio_ingredientes) * cantidad

                carrito.append({
                    'tamano': tamano,
                    'ingredientes': ', '.join(ingredientes) if ingredientes else 'Sin ingredientes',
                    'cantidad': cantidad,
                    'subtotal': subtotal
                })

                session['carrito'] = carrito
                session.modified = True

            total = sum(item['subtotal'] for item in carrito)
            return render_template("pedidos/nuevo.html",
                                   form_cliente=form_cliente,
                                   form_pizza=form_pizza,
                                   carrito=carrito,
                                   total=total)

        elif accion.startswith('quitar_'):
            idx = int(accion.split('_')[1])
            if 0 <= idx < len(carrito):
                carrito.pop(idx)
                session['carrito'] = carrito
                session.modified = True

            total = sum(item['subtotal'] for item in carrito)
            return render_template("pedidos/nuevo.html",
                                   form_cliente=form_cliente,
                                   form_pizza=form_pizza,
                                   carrito=carrito,
                                   total=total)

        elif accion == 'cancelar':
            session.pop('carrito', None)
            flash('Pedido cancelado.', 'error')
            return redirect(url_for('pedidos.nuevo'))

        elif accion == 'terminar':
            carrito = session.get('carrito', [])

            if not carrito:
                flash('Agrega al menos una pizza antes de terminar.', 'error')
                total = 0
                return render_template("pedidos/nuevo.html",
                                       form_cliente=form_cliente,
                                       form_pizza=form_pizza,
                                       carrito=carrito,
                                       total=total)

            # Fuerza validación y llena los errores del formulario
            form_cliente.validate()

            if not form_cliente.errors:
                cliente = Cliente(
                    nombre=form_cliente.nombre.data,
                    direccion=form_cliente.direccion.data,
                    telefono=form_cliente.telefono.data
                )
                db.session.add(cliente)
                db.session.flush()

                total_pedido = sum(item['subtotal'] for item in carrito)

                pedido = Pedido(
                    id_cliente=cliente.id_cliente,
                    fecha=form_cliente.fecha.data,
                    total=total_pedido
                )
                db.session.add(pedido)
                db.session.flush()

                for item in carrito:
                    pizza = Pizza(
                        tamano=item['tamano'],
                        ingredientes=item['ingredientes'],
                        precio=item['subtotal'] / item['cantidad']
                    )
                    db.session.add(pizza)
                    db.session.flush()

                    detalle = DetallePedido(
                        id_pedido=pedido.id_pedido,
                        id_pizza=pizza.id_pizza,
                        cantidad=item['cantidad'],
                        subtotal=item['subtotal']
                    )
                    db.session.add(detalle)

                db.session.commit()
                session.pop('carrito', None)

                flash(f'Pedido registrado correctamente. Total a pagar: ${total_pedido}', 'success')
                return redirect(url_for('pedidos.nuevo'))

            else:
                flash('Completa los datos del cliente antes de terminar.', 'error')
                total = sum(item['subtotal'] for item in carrito)

                return render_template("pedidos/nuevo.html",
                                       form_cliente=form_cliente,
                                       form_pizza=form_pizza,
                                       carrito=carrito,
                                       total=total)

    carrito = session.get('carrito', [])
    total = sum(item['subtotal'] for item in carrito)

    return render_template("pedidos/nuevo.html",
                           form_cliente=form_cliente,
                           form_pizza=form_pizza,
                           carrito=carrito,
                           total=total)