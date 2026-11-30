from flask import Flask, render_template, request, redirect, url_for, flash

from db import conectar

from db import conectar

conexion = conectar()

print("Conectado correctamente")

conexion.close()

app = Flask(__name__)
app.secret_key = "mi_clave_secreta"
@app.route('/')

def inicio():

    return render_template(
        'inicio.html'
    )


@app.route('/carreras')
def listar_carreras():

    conexion = conectar()
    cursor = conexion.cursor(dictionary=True)

    cursor.execute("""
        SELECT c.*,
        COUNT(e.id) cantidad
        FROM carreras c
        LEFT JOIN estudiantes e
        ON c.id=e.carrera_id
        GROUP BY c.id
    """)

    carreras = cursor.fetchall()

    conexion.close()

    return render_template(
        'carreras/lista.html',
        carreras=carreras
    )

@app.route('/carreras/nuevo', methods=['GET','POST'])
def crear_carrera():

    if request.method == 'POST':

        nombre = request.form['nombre']
        descripcion = request.form['descripcion']

        conexion = conectar()
        cursor = conexion.cursor()

        try:

            cursor.execute(
                """
                INSERT INTO carreras(nombre,descripcion)
                VALUES(%s,%s)
                """,
                (nombre, descripcion)
            )

            conexion.commit()

            flash("Carrera creada")

            return redirect('/carreras')

        except Exception as e:
            flash(str(e))

        finally:
            conexion.close()

    return render_template("carreras/form.html")

@app.route('/carreras/<int:id>/editar',
methods=['GET','POST'])

def editar_carrera(id):

    conexion = conectar()
    cursor = conexion.cursor(dictionary=True)

    if request.method == 'POST':

        nombre = request.form['nombre']
        descripcion = request.form['descripcion']

        cursor.execute("""
        UPDATE carreras
        SET nombre=%s,
            descripcion=%s
        WHERE id=%s
        """,
        (nombre,descripcion,id))

        conexion.commit()

        flash("Carrera actualizada")

        return redirect('/carreras')

    cursor.execute(
        "SELECT * FROM carreras WHERE id=%s",
        (id,)
    )

    carrera = cursor.fetchone()

    conexion.close()

    return render_template(
        "carreras/form.html",
        carrera=carrera
    )

@app.route('/carreras/<int:id>/eliminar')
def eliminar_carrera(id):

    conexion = conectar()
    cursor = conexion.cursor()

    cursor.execute(
        """
        SELECT COUNT(*)
        FROM estudiantes
        WHERE carrera_id=%s
        """,
        (id,)
    )

    cantidad = cursor.fetchone()[0]

    if cantidad > 0:

        flash(
            "No se puede eliminar porque tiene estudiantes."
        )

    else:

        cursor.execute(
            "DELETE FROM carreras WHERE id=%s",
            (id,)
        )

        conexion.commit()

        flash("Carrera eliminada")

    conexion.close()

    return redirect('/carreras')

@app.route('/estudiantes')
def listar_estudiantes():

    pagina = request.args.get(
        'pagina',
        1,
        type=int
    )

    buscar = request.args.get(
        'buscar',
        ''
    )

    carrera = request.args.get(
        'carrera',
        ''
    )

    limite = 5

    offset = (pagina - 1) * limite

    conexion = conectar()

    cursor = conexion.cursor(
        dictionary=True
    )

    sql = """
    SELECT e.*,
           c.nombre carrera
    FROM estudiantes e
    JOIN carreras c
    ON e.carrera_id = c.id
    WHERE 1=1
    """

    valores = []

    if buscar:

        sql += """
        AND e.nombre LIKE %s
        """

        valores.append(
            f"%{buscar}%"
        )

    if carrera:

        sql += """
        AND e.carrera_id = %s
        """

        valores.append(
            carrera
        )

    sql += """
    LIMIT %s OFFSET %s
    """

    valores.extend([
        limite,
        offset
    ])

    cursor.execute(
        sql,
        valores
    )

    estudiantes = cursor.fetchall()

    cursor.execute(
        "SELECT * FROM carreras"
    )

    carreras = cursor.fetchall()

    conexion.close()

    return render_template(
        'estudiantes/lista.html',
        estudiantes=estudiantes,
        carreras=carreras,
        pagina=pagina
    )

   

@app.route('/estudiantes/nuevo',
methods=['GET','POST'])

def crear_estudiante():

    conexion = conectar()

    cursor = conexion.cursor(dictionary=True)

    cursor.execute(
        "SELECT * FROM carreras"
    )

    carreras = cursor.fetchall()

    if request.method == 'POST':

        nombre = request.form['nombre']
        email = request.form['email']
        carrera_id = request.form['carrera_id']

        cursor = conexion.cursor()

        try:

            cursor.execute("""
            INSERT INTO estudiantes
            (nombre,email,carrera_id)
            VALUES(%s,%s,%s)
            """,
            (nombre,email,carrera_id))

            conexion.commit()

            flash("Estudiante creado")

            return redirect('/estudiantes')

        except Exception as e:
            flash(str(e))

    return render_template(
        'estudiantes/form.html',
        carreras=carreras
    )

@app.route('/carreras/<int:id>')
def detalle_carrera(id):

    conexion = conectar()
    cursor = conexion.cursor(dictionary=True)

    cursor.execute(
        "SELECT * FROM carreras WHERE id=%s",
        (id,)
    )

    carrera = cursor.fetchone()

    cursor.execute(
        """
        SELECT *
        FROM estudiantes
        WHERE carrera_id=%s
        """,
        (id,)
    )

    estudiantes = cursor.fetchall()

    return render_template(
        "carreras/detalle.html",
        carrera=carrera,
        estudiantes=estudiantes
    )

@app.errorhandler(404)
def pagina_no_encontrada(error):

    return render_template(
        "404.html"
    ),404


@app.route('/estudiantes/<int:id>/editar',
methods=['GET','POST'])
def editar_estudiante(id):

    conexion = conectar()
    cursor = conexion.cursor(dictionary=True)

    cursor.execute(
        "SELECT * FROM carreras"
    )

    carreras = cursor.fetchall()

    if request.method == 'POST':

        nombre = request.form['nombre']
        email = request.form['email']
        carrera_id = request.form['carrera_id']

        cursor = conexion.cursor()

        cursor.execute("""
        UPDATE estudiantes
        SET nombre=%s,
            email=%s,
            carrera_id=%s
        WHERE id=%s
        """,
        (nombre,email,carrera_id,id))

        conexion.commit()

        flash("Estudiante actualizado")

        return redirect('/estudiantes')

    cursor = conexion.cursor(dictionary=True)

    cursor.execute(
        """
        SELECT *
        FROM estudiantes
        WHERE id=%s
        """,
        (id,)
    )

    estudiante = cursor.fetchone()

    conexion.close()

    return render_template(
        'estudiantes/form.html',
        estudiante=estudiante,
        carreras=carreras
    )

@app.route('/estudiantes/<int:id>/eliminar')
def eliminar_estudiante(id):

    conexion = conectar()

    cursor = conexion.cursor()

    cursor.execute(
        """
        DELETE FROM estudiantes
        WHERE id=%s
        """,
        (id,)
    )

    conexion.commit()

    conexion.close()

    flash("Estudiante eliminado")

    return redirect('/estudiantes')


if __name__ == "__main__":
    app.run(debug=True)