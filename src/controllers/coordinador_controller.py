from flask import render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from decorators import rol_required
from src.database import get_db
from src.models.ModelProyecto import ModelProyecto
from src.models.entities.proyecto import Proyecto
from src.models.entities.donacion import Donacion
# Vista principal del coordinador (rol 3)

@login_required
@rol_required(3, 2)  # El rol 3 y 2 pueden entrar
def panel_coordinador():
    '''
    Vista principal del coordinador o administrador.
    - Requiere iniciar sesión.
    - Solo accesible para roles 3 (coordinador) y 2 (admin).
    '''
    db= get_db()
    try:
        #si admin (2) quiere ver todos los proyectos, les mostramos todos
        if int(getattr(current_user, "id_rol",0)) ==2:
            proyectos = ModelProyecto.get_all(db)
        else:
            #si es coordinador (3) solo sus proyectos
            proyectos = ModelProyecto.get_by_user(db, current_user.id)
    finally:
        db.close()
    return render_template('coordinador/panel-coordinador.html', proyectos=proyectos)

# Crear proyecto (GET muestra formulario, POST procesa datos)
@login_required
@rol_required(3, 2)  # El rol 3 y 2 pueden entrar
def crear_proyecto():
    # Vista para crear un nuevo proyecto
    if request.method == 'POST':
        nombre = request.form('nombre', '').strip()
        descripcion = request.form('descripcion', '').strip()
        monto_objetivo = request.form('monto_objetivo', '0').strip()

        if not nombre:
            flash('El nombre del proyecto es obligatorio', 'danger')
            return redirect(url_for('crear_proyecto'))
        
        try: 
            monto_objetivo = float(monto_objetivo or 0)
        except ValueError:
            flash('Monto objetivo invalido', 'danger')
            return redirect(url_for('crear_proyecto'))
        
        db = get_db()
        try:
            proyecto_entity = Proyecto(
                None, nombre, descripcion, monto_objetivo, 0.0, 'acivo', 'activo', None
                )
            success, message = ModelProyecto.create(db, proyecto_entity)
            if success:
                flash('Proyecto creado exitosamente', 'success')
                return redirect(url_for('panel_coordinador'))
            else:
                flash(f'Error al crear proyecto: {message}', 'danger')
                return redirect(url_for('crear_proyecto'))
        finally:
            db.close()

        return render_template('coordinador/crear-proyecto.html')
    
    return render_template('coordinador/crear-proyecto.html')   

@login_required
@rol_required(3, 2)  # El rol 3 y 2 pueden
def editar_proyecto(id_proyecto):
    # Vista para editar un proyecto existente
    db = get_db()
    try:
        proyecto = ModelProyecto.get_by_id(db, id_proyecto)
        if not proyecto:
            flash('Proyecto no encontrado', 'danger')
            return redirect(url_for('panel_coordinador'))
         #si coordinador, verificar que el proyecto le pertenece
        if int(getattr(current_user, "id_rol",0)) ==3 and proyecto.id_usuario != current_user.id:
            flash('No tienes permiso para editar este proyecto', 'danger')
            return redirect(url_for('panel_coordinador'))
        
        if request.method == 'POST':
            proyecto.nombre = request.form('nombre', proyecto.nombre).strip()
            proyecto.descripcion = request.form('descripcion', proyecto.descripcion).strip()

            try:
                proyecto.monto_objetivo = float(request.form('monto_objetivo', proyecto.monto_objetivo).strip())
            except ValueError:
                flash('Monto objetivo invalido', 'danger')
                return redirect(url_for('editar_proyecto', id_proyecto=id_proyecto))
            
            success, message = ModelProyecto.update(db, proyecto)
            if success:
                flash('Proyecto actualizado exitosamente', 'success')
                return redirect(url_for('panel_coordinador'))
            else:
                flash(f'Error al actualizar proyecto: {message}', 'danger')
                return redirect(url_for('editar_proyecto', id_proyecto=id_proyecto))
    finally:
        db.close()
    return redirect(url_for('panel_coordinador'))

@login_required
@rol_required(3, 2)  # El rol 3 y 2 pueden
def ver_donaciones_proyecto(id_proyecto):
    # Vista para ver las donaciones de un proyecto
    db = get_db()
    try:
        proyecto = ModelProyecto.get_by_id(db, id_proyecto)
        if not proyecto:
            flash('Proyecto no encontrado', 'danger')
            return redirect(url_for('panel_coordinador'))
         #si coordinador, verificar que el proyecto le pertenece
        if int(getattr(current_user, "id_rol",0)) ==3 and proyecto.id_usuario != current_user.id:
            flash('No tienes permiso para ver las donaciones de este proyecto', 'danger')
            return redirect(url_for('panel_coordinador'))
        
        donaciones = ModelProyecto.get_donaciones(db, id_proyecto)
    finally:
        db.close()
    return render_template('coordinador/ver-donaciones.html', proyecto=proyecto, donaciones=donaciones)
