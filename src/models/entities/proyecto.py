class Proyecto:
    def __init__(self, id_proyecto, nombre, descripcion, monto_objetivo, monto_recaudado, estado, fecha_creacion):
        self.id_proyecto = id_proyecto
        self.nombre = nombre    
        self.descripcion = descripcion
        self.monto_objetivo = monto_objetivo
        self.monto_recaudado = monto_recaudado
        self.estado = estado
        self.fecha_creacion = fecha_creacion
    
    @classmethod
    def from_row(cls, row):
        "permite crear una instancia de Proyecto a partir de una fila de la base de datos"
        return cls(
            row.get('id_proyecto'),
            row.get('nombre'),
            row.get('descripcion'),
            row.get('monto_objetivo'),
            row.get('monto_recaudado'),
            row.get('estado'),
            row.get('fecha_creacion')
        )