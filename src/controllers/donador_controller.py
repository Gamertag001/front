from flask import render_template
from flask_login import login_required
from decorators import rol_required

# Vista principal del donador (rol 1)
@login_required
@rol_required(1, 2)  # El rol 1 y 2 pueden entrar
def home():
    """
    Vista principal del donador o administrador.
    - Requiere iniciar sesión.
    - Solo accesible para roles 1 (donador) y 2 (admin).
    """
    return render_template('donador/home.html')

