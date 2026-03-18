from flask import Flask, render_template, request, redirect
from flask_mysqldb import MySQL
from config import Config


app = Flask(__name__)
app.config.from_object(Config)

mysql = MySQL(app)

@app.route('/')
def index():
    return render_template('index.html')

 ##CLIENTES
@app.route('/clientes')
def clientes():

    cursor = mysql.connection.cursor()
    cursor.execute("SELECT * FROM clientes")
    clientes = cursor.fetchall()

    return render_template('clientes.html', clientes=clientes)


@app.route('/agregar_cliente', methods=['POST'])
def agregar_cliente():

    cedula = request.form['cedula']
    nombres = request.form['nombres']
    apellidos = request.form['apellidos']
    direccion = request.form['direccion']
    telefono = request.form['telefono']

    cursor = mysql.connection.cursor()

    cursor.execute("""
        INSERT INTO clientes 
        (cedula,nombres,apellidos,direccion,telefono)
        VALUES (%s,%s,%s,%s,%s)
    """,(cedula,nombres,apellidos,direccion,telefono))

    mysql.connection.commit()

    return redirect('/clientes')



@app.route('/editar_cliente/<cedula>')
def editar_cliente(cedula):

    cursor = mysql.connection.cursor()
    cursor.execute("SELECT * FROM clientes WHERE cedula=%s",(cedula,))
    cliente = cursor.fetchone()

    return render_template('editar_cliente.html', cliente=cliente)

@app.route('/actualizar_cliente', methods=['POST'])
def actualizar_cliente():

    cedula = request.form['cedula']
    nombres = request.form['nombres']
    apellidos = request.form['apellidos']
    direccion = request.form['direccion']
    telefono = request.form['telefono']

    cursor = mysql.connection.cursor()

    cursor.execute("""
        UPDATE clientes 
        SET nombres=%s, apellidos=%s, direccion=%s, telefono=%s
        WHERE cedula=%s
    """,(nombres,apellidos,direccion,telefono,cedula))

    mysql.connection.commit()

    return redirect('/clientes')

@app.route('/eliminar_cliente/<cedula>')
def eliminar_cliente(cedula):
    cursor = mysql.connection.cursor()

    # Validar si tiene mascotas
    cursor.execute("SELECT * FROM mascotas WHERE cliente_id = %s", (cedula,))
    mascotas = cursor.fetchall()

    if mascotas:
        return redirect('/clientes?error=1')

    cursor.execute("DELETE FROM clientes WHERE cedula = %s", (cedula,))
    mysql.connection.commit()

    return redirect('/clientes')

 ##MEDICAMENTOS
@app.route('/medicamentos')
def medicamentos():

    cursor = mysql.connection.cursor()
    cursor.execute("SELECT * FROM medicamentos")
    medicamentos = cursor.fetchall()

    return render_template('medicamentos.html', medicamentos=medicamentos)

@app.route('/agregar_medicamento', methods=['POST'])
def agregar_medicamento():

    nombre = request.form['nombre']
    descripcion = request.form['descripcion']
    dosis = request.form['dosis']

    cursor = mysql.connection.cursor()

    cursor.execute("""
        INSERT INTO medicamentos (nombre,descripcion,dosis)
        VALUES (%s,%s,%s)
    """,(nombre,descripcion,dosis))

    mysql.connection.commit()

    return redirect('/medicamentos')

@app.route('/eliminar_medicamento/<int:id>')
def eliminar_medicamento(id):
    cursor = mysql.connection.cursor()

    # Validar si está en uso
    cursor.execute("SELECT * FROM mascotas WHERE medicamento_id = %s", (id,))
    mascotas = cursor.fetchall()

    if mascotas:
        return redirect('/medicamentos?error=1')

    cursor.execute("DELETE FROM medicamentos WHERE id = %s", (id,))
    mysql.connection.commit()

    return redirect('/medicamentos')

@app.route('/editar_medicamento/<id>')
def editar_medicamento(id):

    cursor = mysql.connection.cursor()
    cursor.execute("SELECT * FROM medicamentos WHERE id=%s",(id,))
    medicamento = cursor.fetchone()

    return render_template('editar_medicamento.html', medicamento=medicamento)


@app.route('/actualizar_medicamento', methods=['POST'])
def actualizar_medicamento():

    id = request.form['id']
    nombre = request.form['nombre']
    descripcion = request.form['descripcion']
    dosis = request.form['dosis']

    cursor = mysql.connection.cursor()

    cursor.execute("""
        UPDATE medicamentos
        SET nombre=%s, descripcion=%s, dosis=%s
        WHERE id=%s
    """,(nombre,descripcion,dosis,id))

    mysql.connection.commit()

    return redirect('/medicamentos')

##MASCOTAS
@app.route('/mascotas')
def mascotas():

    cursor = mysql.connection.cursor()

    cursor.execute("""
        SELECT mascotas.id, mascotas.nombre, mascotas.raza,
               mascotas.edad, mascotas.peso,
               clientes.nombres,
               medicamentos.nombre
        FROM mascotas
        JOIN clientes ON mascotas.cliente_id = clientes.cedula
        JOIN medicamentos ON mascotas.medicamento_id = medicamentos.id
    """)

    mascotas = cursor.fetchall()

    return render_template('mascotas.html', mascotas=mascotas)

@app.route('/agregar_mascota', methods=['POST'])
def agregar_mascota():

    nombre = request.form['nombre']
    raza = request.form['raza']
    edad = request.form['edad']
    peso = request.form['peso']
    cliente_id = request.form['cliente_id']
    medicamento_id = request.form['medicamento_id']

    cursor = mysql.connection.cursor()

    cursor.execute("""
        INSERT INTO mascotas
        (nombre,raza,edad,peso,cliente_id,medicamento_id)
        VALUES (%s,%s,%s,%s,%s,%s)
    """,(nombre,raza,edad,peso,cliente_id,medicamento_id))

    mysql.connection.commit()

    return redirect('/mascotas')

@app.route('/editar_mascota/<int:id>')
def editar_mascota(id):
    cursor = mysql.connection.cursor()
    cursor.execute("SELECT * FROM mascotas WHERE id = %s", (id,))
    mascota = cursor.fetchone()
    return render_template('editar_mascota.html', mascota=mascota)

@app.route('/actualizar_mascota', methods=['POST'])
def actualizar_mascota():
    id = request.form['id']
    nombre = request.form['nombre']
    raza = request.form['raza']
    edad = request.form['edad']
    peso = request.form['peso']
    cliente_id = request.form['cliente_id']
    medicamento_id = request.form['medicamento_id']

    cursor = mysql.connection.cursor()
    cursor.execute("""
        UPDATE mascotas 
        SET nombre=%s, raza=%s, edad=%s, peso=%s, cliente_id=%s, medicamento_id=%s
        WHERE id=%s
    """, (nombre, raza, edad, peso, cliente_id, medicamento_id, id))

    mysql.connection.commit()
    return redirect('/mascotas')

@app.route('/eliminar_mascota/<id>')
def eliminar_mascota(id):

    cursor = mysql.connection.cursor()
    cursor.execute("DELETE FROM mascotas WHERE id=%s",(id,))
    mysql.connection.commit()

    return redirect('/mascotas')

##REPORTE
@app.route('/reporte')
def reporte():

    cursor = mysql.connection.cursor()

    cursor.execute("""
        SELECT mascotas.nombre,
               clientes.nombres,
               clientes.apellidos,
               medicamentos.nombre,
               medicamentos.dosis
        FROM mascotas
        JOIN clientes ON mascotas.cliente_id = clientes.cedula
        JOIN medicamentos ON mascotas.medicamento_id = medicamentos.id
    """)

    datos = cursor.fetchall()

    return render_template('reporte.html', datos=datos)



if __name__ == '__main__':
    app.run(debug=True)