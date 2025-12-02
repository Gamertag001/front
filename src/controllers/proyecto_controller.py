# src/controllers/proyecto_controller.py
from flask import render_template, request, redirect, url_for, flash
from src.database import get_db
from src.models.ModelProyecto import ModelProyecto
from src.models.ModelDonacion import ModelDonacion
from flask_login import login_required, current_user
from src.models.entities.donacion import Donacion

def listar_proyectos():
    db = get_db()
    try:
        proyectos = ModelProyecto.get_all(db)
    finally:
        db.close()
    return render_template('proyectos/listar.html', proyectos=proyectos)

def detalle_proyecto(id_proyecto):
    db = get_db()
    try:
        proyecto = ModelProyecto.get_by_id(db, id_proyecto)
        if not proyecto:
            flash('Proyecto no encontrado', 'danger')
            return redirect(url_for('listar_proyectos'))

        donaciones = ModelDonacion.get_by_project(db, id_proyecto)
    finally:
        db.close()

    return render_template('proyectos/detalle.html', proyecto=proyecto, donaciones=donaciones)

@login_required
def formulario_donacion(id_proyecto):
    # Muestra formulario para donar (GET) o procesa donación (POST)
    db = get_db()
    try:
        proyecto = ModelProyecto.get_by_id(db, id_proyecto)
        if not proyecto:
            flash('Proyecto no encontrado', 'danger')
            return redirect(url_for('listar_proyectos'))

        if request.method == 'POST':
            try:
                monto = float(request.form.get('monto', '0'))
            except ValueError:
                flash('Monto inválido', 'danger')
                return redirect(url_for('formulario_donacion', id_proyecto=id_proyecto))

            if monto <= 0:
                flash('El monto debe ser mayor que 0', 'danger')
                return redirect(url_for('formulario_donacion', id_proyecto=id_proyecto))

            # crear donación y actualizar proyecto
            donacion = Donacion(None, current_user.id, id_proyecto, monto, None)
            ok = ModelDonacion.create(db, donacion)
            if ok:
                # actualizar monto recaudado en proyecto
                ModelDonacion.sumar_al_proyecto(db, id_proyecto, monto)
                flash('Gracias por tu donación', 'success')
            else:
                flash('Error procesando la donación', 'danger')

            return redirect(url_for('detalle_proyecto', id_proyecto=id_proyecto))

    finally:
        db.close()

    return render_template('proyectos/donar.html', proyecto=proyecto)
