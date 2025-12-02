from psycopg2.extras import RealDictCursor
from entities.proyecto import Proyecto

class ModelProyecto:
    @classmethod
    def get_all(cls, db):
        # Obtener todos los proyectos de la base de datos
        cursor = None
        try:
            # Usar RealDictCursor para obtener filas como diccionarios
            cursor = db.cursor(cursor_factory=RealDictCursor)
            
            sql = "SELECT id_proyecto, nombre, descripcion, monto_objetivo, monto_recaudado, estado, fecha_creacion FROM proyectos ORDER BY fecha_creacion DESC"
            # Ejecutar la consulta
            cursor.execute(sql)
            rows = cursor.fetchall()
            return [Proyecto.from_row(row) for row in rows] if rows is not None else []
        except Exception as ex:
            print(f"Error al obtener proyectos: {ex}")
            raise Exception(ex)
        finally:
            if cursor is not None:
                cursor.close()

    @classmethod
    def get_by_id(cls, db, id_proyecto):
        # Obtener un proyecto por su ID
        cursor = None
        try:
            # Usar RealDictCursor para obtener filas como diccionarios
            cursor = db.cursor(cursor_factory=RealDictCursor)
            sql = "SELECT id_proyecto, nombre, descripcion, monto_objetivo, monto_recaudado, estado, fecha_creacion FROM proyectos WHERE id_proyecto = %s"
            # Ejecutar la consulta
            cursor.execute(sql, (id_proyecto,))
            row = cursor.fetchone()

            if row is not None:
                return Proyecto.from_row(row)
            else:
                return None
        except Exception as ex:
            print(f"Error al obtener proyecto por ID: {ex}")
            raise Exception(ex)
        finally:
            if cursor is not None:
                cursor.close()
    @classmethod
    def create(cls, db, proyecto: Proyecto):
        cursor = None
        try:
            cursor = db.cursor()
            sql = """ INSERT INTO proyectos (nombre, descripcion, monto_objetivo, monto_recaudado, estado)
                      VALUES (%s, %s, %s, %s, %s) """
            cursor.execute(sql, (proyecto.nombre, 
                                 proyecto.descripcion, 
                                 proyecto.monto_objetivo,
                                 proyecto.monto_recaudado, 
                                 proyecto.id_usuario, 
                                 proyecto.estado))
            db.commit()
            return True
        except Exception as ex:
            db.rollback()
            print(f"Error al crear proyecto: {ex}")
            raise Exception(ex)
        finally:
            if cursor is not None:
                cursor.close()
        
    @classmethod
    def uptade(cls, db, proyecto:Proyecto):
        # Actualizar un proyecto existente
        cursor = None
        try:
            cursor = db.cursor()
            sql = """ UPDATE proyectos
                      SET nombre = %s,
                          descripcion = %s,
                          monto_objetivo = %s,
                          monto_recaudado = %s,
                          estado = %s
                      WHERE id_proyecto = %s """
            cursor.execute(sql, (proyecto.nombre, 
                                 proyecto.descripcion, 
                                 proyecto.monto_objetivo,
                                 proyecto.monto_recaudado, 
                                 proyecto.estado,
                                 proyecto.id_proyecto))
            if cursor.rowcount == 0:
                db.rollback()
                return (False, "Proyecto no encontrado")
            db.commit()
            return (True, None)
        except Exception as ex:
            db.rollback()
            print(f"Error al actualizar proyecto: {ex}")
            return (False, str(ex))
        finally:
            if cursor is not None:
                cursor.close()

    @classmethod
    def delete(cls, db, id_proyecto):
        # Eliminar un proyecto por su ID
        cursor = None
        try:
            cursor = db.cursor()
            sql = "DELETE FROM proyectos WHERE id_proyecto = %s"
            cursor.execute(sql, (id_proyecto,))
            if cursor.rowcount == 0:
                db.rollback()
                return (False, "Proyecto no encontrado")
            db.commit()
            return (True, None)
        except Exception as ex:
            db.rollback()
            print(f"Error al eliminar proyecto: {ex}")
            return (False, str(ex))
        finally:
            if cursor is not None:
                cursor.close()