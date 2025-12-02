from flask import Flask, redirect, url_for, flash
from flask_wtf.csrf import CSRFProtect
from flask_login import LoginManager, login_user, logout_user, login_required
from config import config
from src.database import get_db # Importamos la función de conexión
import sys # Necesario para salir si hay un error crítico
import psycopg2 # Necesario para manejar la excepción de PostgreSQL

# Controladores
from src.controllers import auth_controller # Asumo que auth_controller existe
from src.controllers import admin_controller, donador_controller, disabled_controller # Asumo que existen
from src.controllers import coordinador_controller
from src.controllers import proyecto_controller
from src.controllers import donacion_controller
from src.models.ModelUser import ModelUser

app = Flask(__name__)
# Nota: La configuración se carga antes de todo
app.config.from_object(config['development'])

# Seguridad y login
csrf = CSRFProtect(app)
login_manager_app = LoginManager(app)
login_manager_app.login_view = 'login'


# Cargar usuario activo (usado por Flask-Login)
@login_manager_app.user_loader
def load_user(id):
    # La conexión debe abrirse y cerrarse en esta función
    db = get_db() 
    if db is None:
        # Si la conexión falla aquí, retornamos None
        return None 
        
    # Asumo que ModelUser.get_by_id puede manejar la conexión (db)
    user = ModelUser.get_by_id(db, id)
    db.close()
    return user


# ---------------------- RUTAS PRINCIPALES ----------------------

# rutas de AUTH
app.add_url_rule('/', view_func=auth_controller.index)
app.add_url_rule('/login', view_func=auth_controller.login, methods=['GET', 'POST'])
app.add_url_rule('/logout', view_func=auth_controller.logout)
app.add_url_rule('/register', view_func=auth_controller.register, methods=['GET', 'POST'])

# rutas de ADMIN
app.add_url_rule('/admin', view_func=admin_controller.panel)
app.add_url_rule('/admin/usuarios', view_func=admin_controller.manage_user)
app.add_url_rule('/admin/usuarios/editar/<int:user_id>', view_func=admin_controller.edit_user, methods=['GET', 'POST'])
app.add_url_rule('/admin/usuarios/eliminar/<int:user_id>', view_func=admin_controller.delete_user)
app.add_url_rule('/admin/usuarios/activar/<int:user_id>', view_func=admin_controller.toggle_user_status, methods=['POST'])


# rutas de DONADOR
app.add_url_rule('/home', view_func=donador_controller.home)

# ruta de USUARIO DESACTIVADO
app.add_url_rule('/disabled', view_func=disabled_controller.disabled_page)

#rutas de COORDINADOR
app.add_url_rule('/coordinador', view_func=coordinador_controller.panel_coordinador)
app.add_url_rule('/coordinador/proyecto/crear', view_func=coordinador_controller.crear_proyecto, methods=['GET','POST'])
app.add_url_rule('/coordinador/proyecto/editar/<int:id_proyecto>', view_func=coordinador_controller.editar_proyecto, methods=['GET','POST'])
app.add_url_rule('/coordinador/proyecto/eliminar/<int:id_proyecto>', view_func=coordinador_controller.eliminar_proyecto)
app.add_url_rule('/coordinador/proyecto/<int:id_proyecto>/donaciones', view_func=coordinador_controller.ver_donaciones_proyecto)

# rutas de PROYECTOS PUBLICOS
app.add_url_rule('/proyectos', view_func=proyecto_controller.listar_proyectos)
app.add_url_rule('/proyecto/<int:id_proyecto>', view_func=proyecto_controller.detalle_proyecto)
app.add_url_rule('/proyecto/<int:id_proyecto>/donar', view_func=proyecto_controller.formulario_donacion, methods=['GET','POST'])

# rutas de DONACIONES
app.add_url_rule('/donaciones/historial', view_func=donacion_controller.historial_donaciones_usuario)
app.add_url_rule('/api/donaciones/crear', view_func=donacion_controller.api


# ---------------------- MANEJADORES DE ERRORES ----------------------
def status_401(error):
    flash("Debes iniciar sesión para acceder a esta página.")
    return redirect(url_for('login'))

def status_404(error):
    return "Página no encontrada", 404


# ---------------------- MAIN (Con Verificación de BD) ----------------------
if __name__ == '__main__':
    
    # === MODIFICACIÓN 1: Verificación de Conexión a la BD ===
    print("--- Verificando conexión inicial a la Base de Datos ---")
    
    # 1. Intentamos obtener una conexión de prueba
    test_conn = get_db()
    
    if test_conn is None:
        # 2. Si get_db() devuelve None (fallo), mostramos el error y detenemos el script
        print("❌ ERROR CRÍTICO: Fallo la conexión a la Base de Datos. El servidor no se iniciará.")
        sys.exit(1)
    else:
        # 3. Si la conexión fue exitosa, la cerramos inmediatamente y confirmamos
        try:
            test_conn.close()
            print("✅ Conexión a la Base de Datos verificada con éxito.")
        except Exception:
            # Manejo de error para si la conexión ya estaba cerrada
            pass
            
    
    # === MODIFICACIÓN 2: Ejecución de la Aplicación ===
    print("--- Inicializando aplicación Flask ---")
    
    app.register_error_handler(401, status_401)
    app.register_error_handler(404, status_404)
    app.run(debug=True)