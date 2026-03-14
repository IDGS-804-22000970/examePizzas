from . import consultas
from flask import render_template, request
from models import db, Pedido, Cliente, DetallePedido

DIAS = {
    0: 'lunes', 1: 'martes', 2: 'miércoles',
    3: 'jueves', 4: 'viernes', 5: 'sábado', 6: 'domingo'
}

MESES = {
    1: 'enero', 2: 'febrero', 3: 'marzo', 4: 'abril',
    5: 'mayo', 6: 'junio', 7: 'julio', 8: 'agosto',
    9: 'septiembre', 10: 'octubre', 11: 'noviembre', 12: 'diciembre'
}

@consultas.route("/consultas/dia", methods=['GET', 'POST'])
def por_dia():
    resultados = []
    total_dia = 0
    busqueda = ''
    agrupado = {}
    buscado = False

    if request.method == 'POST':
        buscado = True
        busqueda = request.form.get('valor', '').strip().lower()
        todos = Pedido.query.join(Cliente).all()

        # Intentar filtrar por dia especifico
        for pedido in todos:
            nombre_dia = DIAS.get(pedido.fecha.weekday(), '')
            if busqueda and nombre_dia == busqueda:
                resultados.append(pedido)
                total_dia += pedido.total

        # Si no encontro nada o busqueda vacia, agrupar todo
        if not resultados:
            for pedido in todos:
                nombre_dia = DIAS.get(pedido.fecha.weekday(), '')
                if nombre_dia not in agrupado:
                    agrupado[nombre_dia] = {'pedidos': [], 'total': 0}
                agrupado[nombre_dia]['pedidos'].append(pedido)
                agrupado[nombre_dia]['total'] += pedido.total

    return render_template("consultas/por_dia.html",
                           resultados=resultados,
                           total_dia=total_dia,
                           busqueda=busqueda,
                           agrupado=agrupado,
                           buscado=buscado)

@consultas.route("/consultas/mes", methods=['GET', 'POST'])
def por_mes():
    resultados = []
    total_mes = 0
    busqueda = ''
    agrupado = {}
    buscado = False

    if request.method == 'POST':
        buscado = True
        busqueda = request.form.get('valor', '').strip().lower()
        todos = Pedido.query.join(Cliente).all()

        for pedido in todos:
            nombre_mes = MESES.get(pedido.fecha.month, '')
            if busqueda and nombre_mes == busqueda:
                resultados.append(pedido)
                total_mes += pedido.total

        if not resultados:
            for pedido in todos:
                nombre_mes = MESES.get(pedido.fecha.month, '')
                if nombre_mes not in agrupado:
                    agrupado[nombre_mes] = {'pedidos': [], 'total': 0}
                agrupado[nombre_mes]['pedidos'].append(pedido)
                agrupado[nombre_mes]['total'] += pedido.total

    return render_template("consultas/por_mes.html",
                           resultados=resultados,
                           total_mes=total_mes,
                           busqueda=busqueda,
                           agrupado=agrupado,
                           buscado=buscado)

@consultas.route("/consultas/detalle/<int:id_pedido>")
def detalle(id_pedido):
    pedido = Pedido.query.get_or_404(id_pedido)
    detalles = DetallePedido.query.filter_by(id_pedido=id_pedido).all()
    return render_template("consultas/detalle.html",
                           pedido=pedido,
                           detalles=detalles)